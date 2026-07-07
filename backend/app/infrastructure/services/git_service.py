import os
import asyncio
import re
import shutil
from pathlib import Path
from uuid import UUID
from typing import Optional
from dataclasses import dataclass

from app.application.interfaces import IGitService, ConflictInfo, DiffInfo
from app.core.config import get_settings
from app.core.exceptions import GitOperationException, RepositoryNotFoundException

settings = get_settings()


class GitService(IGitService):
    def __init__(self):
        self.repos_base_path = Path(settings.repos_base_path)
        self.repos_base_path.mkdir(parents=True, exist_ok=True)
    
    def _get_repo_path(self, repo_id: UUID) -> Path:
        return self.repos_base_path / str(repo_id)
    
    async def _run_git_command(self, repo_path: Path, *args) -> str:
        """Run a git command and return the output."""
        cmd = ["git"] + list(args)
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            cwd=repo_path,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await proc.communicate()
        
        if proc.returncode != 0:
            error_msg = stderr.decode() if stderr else "Unknown git error"
            raise GitOperationException(error_msg)
        
        return stdout.decode().strip()
    
    async def detect_conflicts(
        self,
        repo_id: UUID,
        source_branch: str,
        target_branch: str
    ) -> list[ConflictInfo]:
        """Detect merge conflicts between two branches."""
        repo_path = self._get_repo_path(repo_id)
        
        if not repo_path.exists():
            raise RepositoryNotFoundException(str(repo_id))
        
        # First, ensure we're on the target branch
        try:
            await self._run_git_command(repo_path, "checkout", target_branch)
        except GitOperationException as e:
            raise GitOperationException(f"Failed to checkout {target_branch}: {e}")
        
        # Attempt merge (this will create conflicts if any)
        try:
            await self._run_git_command(repo_path, "merge", "--no-commit", source_branch)
        except GitOperationException:
            # Merge conflict is expected in some cases
            pass
        
        # Find all conflicted files
        status_output = await self._run_git_command(repo_path, "diff", "--name-only", "--diff-filter=U")
        
        if not status_output:
            return []
        
        conflicted_files = status_output.split("\n")
        conflicts = []
        
        for file_path in conflicted_files:
            if not file_path.strip():
                continue
            
            try:
                # Get the conflicted content from the index
                ours_content = await self._get_conflicted_content(repo_path, file_path, "ours")
                theirs_content = await self._get_conflicted_content(repo_path, file_path, "theirs")
                base_content = await self._get_base_content(repo_path, file_path, source_branch, target_branch)
                
                conflicts.append(ConflictInfo(
                    file_path=file_path,
                    base_content=base_content,
                    ours_content=ours_content,
                    theirs_content=theirs_content
                ))
            except Exception as e:
                # Skip files we can't read
                continue
        
        return conflicts
    
    async def _get_conflicted_content(self, repo_path: Path, file_path: str, stage: str) -> str:
        """Get content from a specific stage of a conflicted file."""
        stage_num = "1" if stage == "base" else "2" if stage == "ours" else "3"
        
        try:
            content = await self._run_git_command(
                repo_path, "show", f":{stage_num}:{file_path}"
            )
            return content
        except GitOperationException:
            return ""
    
    async def _get_base_content(
        self, 
        repo_path: Path, 
        file_path: str, 
        source_branch: str, 
        target_branch: str
    ) -> Optional[str]:
        """Get the base (common ancestor) content."""
        try:
            merge_base = await self._run_git_command(
                repo_path, "merge-base", source_branch, target_branch
            )
            
            if merge_base:
                content = await self._run_git_command(
                    repo_path, "show", f"{merge_base}:{file_path}"
                )
                return content
        except GitOperationException:
            pass
        
        return None
    
    async def get_file_diff(
        self,
        repo_id: UUID,
        file_path: str,
        source_branch: str,
        target_branch: str
    ) -> DiffInfo:
        """Get the diff for a specific file between branches."""
        repo_path = self._get_repo_path(repo_id)
        
        try:
            diff_output = await self._run_git_command(
                repo_path, "diff", source_branch, target_branch, "--", file_path
            )
            
            # Parse the diff to get old and new content
            old_content = await self._run_git_command(
                repo_path, "show", f"{source_branch}:{file_path}"
            )
            new_content = await self._run_git_command(
                repo_path, "show", f"{target_branch}:{file_path}"
            )
            
            return DiffInfo(
                file_path=file_path,
                old_content=old_content,
                new_content=new_content,
                status="modified"
            )
        except GitOperationException:
            return DiffInfo(
                file_path=file_path,
                old_content=None,
                new_content=None,
                status="unknown"
            )
    
    async def get_branches_diff(
        self,
        repo_id: UUID,
        source_branch: str,
        target_branch: str
    ) -> list[DiffInfo]:
        """Get all differences between two branches."""
        repo_path = self._get_repo_path(repo_id)
        
        try:
            # Get list of changed files
            diff_output = await self._run_git_command(
                repo_path, "diff", "--name-status", source_branch, target_branch
            )
            
            if not diff_output:
                return []
            
            diffs = []
            for line in diff_output.split("\n"):
                if not line.strip():
                    continue
                
                parts = line.split("\t")
                if len(parts) >= 2:
                    status = parts[0]
                    file_path = parts[1]
                    
                    diffs.append(DiffInfo(
                        file_path=file_path,
                        old_content=None,
                        new_content=None,
                        status=status
                    ))
            
            return diffs
        except GitOperationException:
            return []
    
    async def write_resolved_content(
        self,
        repo_id: UUID,
        file_path: str,
        content: str
    ) -> None:
        """Write resolved content to a file (stages it for commit)."""
        repo_path = self._get_repo_path(repo_id)
        full_path = repo_path / file_path
        
        # Write the resolved content
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_text(content)
        
        # Stage the file
        await self._run_git_command(repo_path, "add", file_path)
    
    async def abort_merge(self, repo_id: UUID) -> None:
        """Abort an in-progress merge."""
        repo_path = self._get_repo_path(repo_id)
        
        try:
            await self._run_git_command(repo_path, "merge", "--abort")
        except GitOperationException:
            # If merge couldn't be aborted, try resetting
            await self._run_git_command(repo_path, "reset", "--hard")
    
    async def get_merge_base(self, repo_id: UUID, branch1: str, branch2: str) -> str:
        """Get the merge base of two branches."""
        repo_path = self._get_repo_path(repo_id)
        
        return await self._run_git_command(repo_path, "merge-base", branch1, branch2)

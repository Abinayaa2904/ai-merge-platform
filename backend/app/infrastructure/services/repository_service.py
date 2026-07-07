import os
import asyncio
import shutil
from pathlib import Path
from uuid import UUID
from typing import Optional

from app.application.interfaces import IRepositoryService
from app.domain.entities import Repository, Branch
from app.core.config import get_settings
from app.core.exceptions import GitOperationException, InvalidRepositoryException, RepositoryNotFoundException

settings = get_settings()


class RepositoryService(IRepositoryService):
    def __init__(self):
        self.repos_base_path = Path(settings.repos_base_path)
        self.repos_base_path.mkdir(parents=True, exist_ok=True)
    
    def _get_repo_path(self, repo_id: UUID) -> Path:
        return self.repos_base_path / str(repo_id)
    
    async def _run_git_command(self, repo_path: Path, *args, check: bool = True) -> str:
        """Run a git command and return the output."""
        cmd = ["git"] + list(args)
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            cwd=repo_path,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await proc.communicate()
        
        output = stdout.decode().strip()
        error = stderr.decode().strip()
        
        if check and proc.returncode != 0:
            raise GitOperationException(f"Git command failed: {error}")
        
        return output
    
    async def clone_repository(self, repo_id: UUID, remote_url: str) -> Repository:
        """Clone a git repository to local storage."""
        repo_path = self._get_repo_path(repo_id)
        
        # Remove existing repo if any
        if repo_path.exists():
            shutil.rmtree(repo_path)
        
        try:
            # Clone the repository
            await self._run_git_command(
                self.repos_base_path,
                "clone",
                "--bare",  # Bare clone for efficiency
                remote_url,
                str(repo_id)
            )
            
            # Get the repo name from URL
            repo_name = self._extract_repo_name(remote_url)
            
            # Create the repository entity
            repository = Repository(
                id=repo_id,
                name=repo_name,
                path=str(repo_path),
                remote_url=remote_url
            )
            
            return repository
        except GitOperationException as e:
            raise InvalidRepositoryException(str(e))
    
    def _extract_repo_name(self, url: str) -> str:
        """Extract repository name from URL."""
        # Handle both HTTPS and SSH URLs
        if url.endswith(".git"):
            url = url[:-4]
        
        parts = url.rstrip("/").split("/")
        return parts[-1] if parts else "unknown"
    
    async def get_repository(self, repo_id: UUID) -> Optional[Repository]:
        """Get repository by ID."""
        repo_path = self._get_repo_path(repo_id)
        
        if not repo_path.exists():
            return None
        
        # Get repo info
        try:
            name = await self._run_git_command(repo_path, "rev-parse", "--show-toplevel")
            name = Path(name).name
            
            return Repository(
                id=repo_id,
                name=name,
                path=str(repo_path),
                remote_url=""
            )
        except GitOperationException:
            return None
    
    async def list_branches(self, repo_id: UUID) -> list[Branch]:
        """List all branches in the repository."""
        repo_path = self._get_repo_path(repo_id)
        
        if not repo_path.exists():
            raise RepositoryNotFoundException(str(repo_id))
        
        # Get current branch
        current_branch = await self._run_git_command(repo_path, "rev-parse", "--abbrev-ref", "HEAD")
        
        # Get all branches
        branches_output = await self._run_git_command(repo_path, "branch", "-a")
        
        branches = []
        for line in branches_output.split("\n"):
            line = line.strip()
            if not line:
                continue
            
            # Skip remote tracking branches for simplicity
            if line.startswith("remotes/"):
                continue
            
            is_head = line.startswith("*")
            branch_name = line.lstrip("* ").strip()
            
            if branch_name:
                branches.append(Branch(
                    name=branch_name,
                    is_head=is_head
                ))
        
        return branches
    
    async def checkout_branch(self, repo_id: UUID, branch_name: str) -> None:
        """Checkout a specific branch."""
        repo_path = self._get_repo_path(repo_id)
        
        if not repo_path.exists():
            raise RepositoryNotFoundException(str(repo_id))
        
        try:
            await self._run_git_command(repo_path, "checkout", branch_name)
        except GitOperationException as e:
            raise GitOperationException(f"Failed to checkout branch {branch_name}: {e}")
    
    async def get_file_content(self, repo_id: UUID, file_path: str, ref: Optional[str] = None) -> str:
        """Get file content at a specific ref (branch/commit)."""
        repo_path = self._get_repo_path(repo_id)
        
        if not repo_path.exists():
            raise RepositoryNotFoundException(str(repo_id))
        
        try:
            if ref:
                content = await self._run_git_command(repo_path, "show", f"{ref}:{file_path}")
            else:
                content = await self._run_git_command(repo_path, "show", f"HEAD:{file_path}")
            return content
        except GitOperationException:
            return ""
    
    async def commit_merge(self, repo_id: UUID, message: str, author_name: str, author_email: str) -> str:
        """Commit the merge changes and return the commit SHA."""
        repo_path = self._get_repo_path(repo_id)
        
        if not repo_path.exists():
            raise RepositoryNotFoundException(str(repo_id))
        
        try:
            # Set git identity
            await self._run_git_command(repo_path, "config", "user.name", author_name)
            await self._run_git_command(repo_path, "config", "user.email", author_email)
            
            # Stage all resolved files
            await self._run_git_command(repo_path, "add", "-A")
            
            # Commit
            await self._run_git_command(repo_path, "commit", "-m", message)
            
            # Get commit SHA
            commit_sha = await self._run_git_command(repo_path, "rev-parse", "HEAD")
            
            return commit_sha
        except GitOperationException as e:
            raise GitOperationException(f"Failed to commit merge: {e}")
    
    async def push_changes(self, repo_id: UUID) -> None:
        """Push merged changes to remote."""
        repo_path = self._get_repo_path(repo_id)
        
        if not repo_path.exists():
            raise RepositoryNotFoundException(str(repo_id))
        
        try:
            await self._run_git_command(repo_path, "push")
        except GitOperationException as e:
            raise GitOperationException(f"Failed to push changes: {e}")
    
    async def delete_repository(self, repo_id: UUID) -> None:
        """Delete a repository from local storage."""
        repo_path = self._get_repo_path(repo_id)
        
        if repo_path.exists():
            shutil.rmtree(repo_path)

from uuid import UUID
from dataclasses import dataclass
from app.application.interfaces import IRepositoryService


@dataclass
class CommitResult:
    success: bool
    commit_sha: str | None = None
    error: str | None = None


class CommitMergeUseCase:
    def __init__(self, repo_service: IRepositoryService):
        self._repo_service = repo_service
    
    async def execute(
        self,
        repo_id: UUID,
        source_branch: str,
        target_branch: str,
        author_name: str,
        author_email: str,
        push: bool = True
    ) -> CommitResult:
        """
        Commit the merged changes.
        
        Args:
            repo_id: Repository ID
            source_branch: Source branch name
            target_branch: Target branch name
            author_name: Name of the commit author
            author_email: Email of the commit author
            push: Whether to push changes to remote
            
        Returns:
            CommitResult with commit SHA or error
        """
        try:
            message = f"Merge branch '{source_branch}' into '{target_branch}'"
            
            commit_sha = await self._repo_service.commit_merge(
                repo_id, message, author_name, author_email
            )
            
            if push:
                await self._repo_service.push_changes(repo_id)
            
            return CommitResult(
                success=True,
                commit_sha=commit_sha
            )
        except Exception as e:
            return CommitResult(
                success=False,
                error=str(e)
            )

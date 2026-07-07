from abc import ABC, abstractmethod
from uuid import UUID
from typing import Optional
from app.domain.entities import Repository, Branch


class IRepositoryService(ABC):
    @abstractmethod
    async def clone_repository(self, repo_id: UUID, remote_url: str) -> Repository:
        """Clone a git repository to local storage"""
        pass
    
    @abstractmethod
    async def get_repository(self, repo_id: UUID) -> Optional[Repository]:
        """Get repository by ID"""
        pass
    
    @abstractmethod
    async def list_branches(self, repo_id: UUID) -> list[Branch]:
        """List all branches in the repository"""
        pass
    
    @abstractmethod
    async def checkout_branch(self, repo_id: UUID, branch_name: str) -> None:
        """Checkout a specific branch"""
        pass
    
    @abstractmethod
    async def get_file_content(self, repo_id: UUID, file_path: str, ref: Optional[str] = None) -> str:
        """Get file content at a specific ref (branch/commit)"""
        pass
    
    @abstractmethod
    async def commit_merge(self, repo_id: UUID, message: str, author_name: str, author_email: str) -> str:
        """Commit the merge changes and return the commit SHA"""
        pass
    
    @abstractmethod
    async def push_changes(self, repo_id: UUID) -> None:
        """Push merged changes to remote"""
        pass
    
    @abstractmethod
    async def delete_repository(self, repo_id: UUID) -> None:
        """Delete a repository from local storage"""
        pass

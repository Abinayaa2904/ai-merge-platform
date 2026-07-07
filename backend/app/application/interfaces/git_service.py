from abc import ABC, abstractmethod
from uuid import UUID
from typing import Optional
from dataclasses import dataclass


@dataclass
class ConflictInfo:
    file_path: str
    base_content: Optional[str]
    ours_content: str
    theirs_content: str


@dataclass  
class DiffInfo:
    file_path: str
    old_content: Optional[str]
    new_content: Optional[str]
    status: str  # added, modified, deleted


class IGitService(ABC):
    @abstractmethod
    async def detect_conflicts(
        self, 
        repo_id: UUID, 
        source_branch: str, 
        target_branch: str
    ) -> list[ConflictInfo]:
        """Detect merge conflicts between two branches"""
        pass
    
    @abstractmethod
    async def get_file_diff(
        self, 
        repo_id: UUID, 
        file_path: str, 
        source_branch: str, 
        target_branch: str
    ) -> DiffInfo:
        """Get the diff for a specific file between branches"""
        pass
    
    @abstractmethod
    async def get_branches_diff(
        self, 
        repo_id: UUID, 
        source_branch: str, 
        target_branch: str
    ) -> list[DiffInfo]:
        """Get all differences between two branches"""
        pass
    
    @abstractmethod
    async def write_resolved_content(
        self, 
        repo_id: UUID, 
        file_path: str, 
        content: str
    ) -> None:
        """Write resolved content to a file (stages it for commit)"""
        pass
    
    @abstractmethod
    async def abort_merge(self, repo_id: UUID) -> None:
        """Abort an in-progress merge"""
        pass
    
    @abstractmethod
    async def get_merge_base(self, repo_id: UUID, branch1: str, branch2: str) -> str:
        """Get the merge base of two branches"""
        pass

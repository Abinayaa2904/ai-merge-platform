from pydantic import BaseModel, Field, EmailStr
from uuid import UUID
from datetime import datetime
from typing import Optional


class CommitMergeRequest(BaseModel):
    source_branch: str = Field(..., description="Source branch name")
    target_branch: str = Field(..., description="Target branch name")
    author_name: str = Field(..., description="Commit author name")
    author_email: EmailStr = Field(..., description="Commit author email")
    push: bool = Field(default=True, description="Whether to push to remote")


class CommitMergeResponse(BaseModel):
    success: bool
    commit_sha: Optional[str] = None
    error: Optional[str] = None


class MergeAttemptResponse(BaseModel):
    id: UUID
    repository_id: UUID
    source_branch: str
    target_branch: str
    status: str
    action: str
    resolved_files: int
    conflict_files: int
    commit_sha: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class MergeProgressResponse(BaseModel):
    total_conflicts: int
    resolved_conflicts: int
    current_file: Optional[str] = None
    status: str  # "analyzing", "generating", "completed", "failed"
    message: Optional[str] = None

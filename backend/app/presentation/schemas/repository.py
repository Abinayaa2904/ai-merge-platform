from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional


class RepositoryCreate(BaseModel):
    remote_url: str = Field(..., description="Git remote URL (HTTPS or SSH)")


class RepositoryResponse(BaseModel):
    id: UUID
    name: str
    path: str
    remote_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    last_branch: Optional[str] = None
    last_target_branch: Optional[str] = None

    class Config:
        from_attributes = True


class BranchResponse(BaseModel):
    name: str
    is_head: bool = False
    last_commit_sha: Optional[str] = None
    last_commit_message: Optional[str] = None
    author: Optional[str] = None

    class Config:
        from_attributes = True


class BranchListResponse(BaseModel):
    branches: list[BranchResponse]
    current_branch: str

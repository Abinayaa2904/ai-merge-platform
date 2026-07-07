from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional


class ConflictInfoResponse(BaseModel):
    file_path: str
    base_content: Optional[str] = None
    ours_content: str
    theirs_content: str


class ConflictDetectionRequest(BaseModel):
    source_branch: str = Field(..., description="Branch with changes to merge")
    target_branch: str = Field(..., description="Branch to merge into")


class ConflictDetectionResponse(BaseModel):
    source_branch: str
    target_branch: str
    conflicts: list[ConflictInfoResponse]
    total_conflicts: int


class ConflictAnalysisResponse(BaseModel):
    file_path: str
    explanation: str
    why_conflict: str
    semantic_difference: str
    suggested_resolution: str
    confidence: float


class MergeSuggestionResponse(BaseModel):
    file_path: str
    resolved_content: str
    explanation: str
    changes_made: list[str]
    confidence: float


class ConflictUpdateRequest(BaseModel):
    resolved_content: str = Field(..., description="The resolved file content")


class ConflictResponse(BaseModel):
    id: UUID
    repository_id: UUID
    file_path: str
    source_branch: str
    target_branch: str
    base_content: Optional[str] = None
    ours_content: Optional[str] = None
    theirs_content: Optional[str] = None
    ai_analysis: Optional[str] = None
    ai_merge_suggestion: Optional[str] = None
    conflict_reason: Optional[str] = None
    resolved_content: Optional[str] = None
    is_resolved: bool = False
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ConflictListResponse(BaseModel):
    conflicts: list[ConflictResponse]
    total: int
    resolved: int
    unresolved: int

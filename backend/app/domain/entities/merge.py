from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional
from enum import Enum


class MergeStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class MergeAction(str, Enum):
    NONE = "none"
    AUTO_MERGED = "auto_merged"
    AI_RESOLVED = "ai_resolved"
    MANUAL_RESOLVED = "manual_resolved"


@dataclass
class MergeAttempt:
    id: UUID = field(default_factory=uuid4)
    repository_id: UUID = field(default_factory=uuid4)
    
    source_branch: str = ""
    target_branch: str = ""
    
    status: MergeStatus = MergeStatus.PENDING
    action: MergeAction = MergeAction.NONE
    
    resolved_files: int = 0
    conflict_files: int = 0
    
    commit_sha: Optional[str] = None
    error_message: Optional[str] = None
    
    created_at: datetime = field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    
    def mark_completed(self, commit_sha: str) -> None:
        self.status = MergeStatus.COMPLETED
        self.commit_sha = commit_sha
        self.completed_at = datetime.utcnow()
    
    def mark_failed(self, error: str) -> None:
        self.status = MergeStatus.FAILED
        self.error_message = error
        self.completed_at = datetime.utcnow()

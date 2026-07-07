from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional


@dataclass
class ConflictHunk:
    start_line: int
    end_line: int
    content: str
    source: str  # "ours" or "theirs"


@dataclass
class Conflict:
    id: UUID = field(default_factory=uuid4)
    repository_id: UUID = field(default_factory=uuid4)
    file_path: str = ""
    
    # Branch information
    source_branch: str = ""
    target_branch: str = ""
    
    # Original content
    base_content: Optional[str] = None
    ours_content: Optional[str] = None
    theirs_content: Optional[str] = None
    
    # AI Analysis
    ai_analysis: Optional[str] = None
    ai_merge_suggestion: Optional[str] = None
    conflict_reason: Optional[str] = None
    
    # Resolution
    resolved_content: Optional[str] = None
    is_resolved: bool = False
    
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    
    def update_timestamp(self) -> None:
        self.updated_at = datetime.utcnow()

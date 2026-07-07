from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional


@dataclass
class Branch:
    id: UUID = field(default_factory=uuid4)
    name: str = ""
    is_head: bool = False
    last_commit_sha: Optional[str] = None
    last_commit_message: Optional[str] = None
    author: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    
    @classmethod
    def from_git_ref(cls, name: str, sha: Optional[str] = None) -> "Branch":
        return cls(name=name, last_commit_sha=sha)

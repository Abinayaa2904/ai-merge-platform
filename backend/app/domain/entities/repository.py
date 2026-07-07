from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional


@dataclass
class Repository:
    id: UUID = field(default_factory=uuid4)
    name: str = ""
    path: str = ""
    remote_url: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    last_branch: Optional[str] = None
    last_target_branch: Optional[str] = None
    
    def update_timestamp(self) -> None:
        self.updated_at = datetime.utcnow()

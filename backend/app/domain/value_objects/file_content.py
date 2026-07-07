from dataclasses import dataclass
from typing import Optional


@dataclass
class FileContent:
    path: str
    content: str
    language: Optional[str] = None
    is_binary: bool = False
    size: int = 0
    
    def __post_init__(self):
        if self.size == 0:
            self.size = len(self.content.encode('utf-8'))


@dataclass
class DiffResult:
    file_path: str
    status: str  # added, modified, deleted, renamed
    old_content: Optional[str] = None
    new_content: Optional[str] = None
    hunks: list[dict] = None
    
    def __post_init__(self):
        if self.hunks is None:
            self.hunks = []

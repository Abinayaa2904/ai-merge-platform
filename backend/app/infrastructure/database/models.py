from sqlalchemy import Column, String, DateTime, Boolean, Integer, Text, ForeignKey, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
from uuid import uuid4
import enum

from .connection import Base


class MergeStatusEnum(str, enum.Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class MergeActionEnum(str, enum.Enum):
    NONE = "none"
    AUTO_MERGED = "auto_merged"
    AI_RESOLVED = "ai_resolved"
    MANUAL_RESOLVED = "manual_resolved"


class RepositoryModel(Base):
    __tablename__ = "repositories"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    name = Column(String(255), nullable=False)
    path = Column(String(500), nullable=False, unique=True)
    remote_url = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_branch = Column(String(255), nullable=True)
    last_target_branch = Column(String(255), nullable=True)
    
    conflicts = relationship("ConflictModel", back_populates="repository", cascade="all, delete-orphan")
    merges = relationship("MergeAttemptModel", back_populates="repository", cascade="all, delete-orphan")


class ConflictModel(Base):
    __tablename__ = "conflicts"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    repository_id = Column(UUID(as_uuid=True), ForeignKey("repositories.id"), nullable=False)
    
    file_path = Column(String(500), nullable=False)
    source_branch = Column(String(255), nullable=False)
    target_branch = Column(String(255), nullable=False)
    
    base_content = Column(Text, nullable=True)
    ours_content = Column(Text, nullable=True)
    theirs_content = Column(Text, nullable=True)
    
    ai_analysis = Column(Text, nullable=True)
    ai_merge_suggestion = Column(Text, nullable=True)
    conflict_reason = Column(Text, nullable=True)
    
    resolved_content = Column(Text, nullable=True)
    is_resolved = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    repository = relationship("RepositoryModel", back_populates="conflicts")


class MergeAttemptModel(Base):
    __tablename__ = "merge_attempts"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    repository_id = Column(UUID(as_uuid=True), ForeignKey("repositories.id"), nullable=False)
    
    source_branch = Column(String(255), nullable=False)
    target_branch = Column(String(255), nullable=False)
    
    status = Column(SQLEnum(MergeStatusEnum), default=MergeStatusEnum.PENDING)
    action = Column(SQLEnum(MergeActionEnum), default=MergeActionEnum.NONE)
    
    resolved_files = Column(Integer, default=0)
    conflict_files = Column(Integer, default=0)
    
    commit_sha = Column(String(40), nullable=True)
    error_message = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    
    repository = relationship("RepositoryModel", back_populates="merges")

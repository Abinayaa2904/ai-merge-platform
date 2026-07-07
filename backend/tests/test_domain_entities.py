import pytest
from datetime import datetime
from uuid import uuid4

from app.domain.entities import Repository, Branch, Conflict, MergeAttempt, MergeStatus, MergeAction


class TestRepository:
    def test_create_repository(self):
        """Test repository entity creation."""
        repo = Repository(
            name="test-repo",
            path="/tmp/test",
            remote_url="https://github.com/test/repo.git"
        )
        
        assert repo.name == "test-repo"
        assert repo.path == "/tmp/test"
        assert repo.remote_url == "https://github.com/test/repo.git"
        assert repo.id is not None
        assert repo.created_at is not None
        assert repo.updated_at is not None
        assert repo.last_branch is None
        assert repo.last_target_branch is None
    
    def test_repository_update_timestamp(self):
        """Test repository timestamp update."""
        repo = Repository(name="test")
        original_updated = repo.updated_at
        
        repo.update_timestamp()
        
        assert repo.updated_at >= original_updated


class TestBranch:
    def test_create_branch(self):
        """Test branch entity creation."""
        branch = Branch(
            name="feature/test",
            is_head=True
        )
        
        assert branch.name == "feature/test"
        assert branch.is_head is True
        assert branch.id is not None
    
    def test_branch_from_git_ref(self):
        """Test branch creation from git reference."""
        branch = Branch.from_git_ref("main", "abc123")
        
        assert branch.name == "main"
        assert branch.last_commit_sha == "abc123"


class TestConflict:
    def test_create_conflict(self):
        """Test conflict entity creation."""
        conflict = Conflict(
            repository_id=uuid4(),
            file_path="src/main.py",
            source_branch="feature-a",
            target_branch="main",
            ours_content="print('a')",
            theirs_content="print('b')"
        )
        
        assert conflict.file_path == "src/main.py"
        assert conflict.source_branch == "feature-a"
        assert conflict.target_branch == "main"
        assert conflict.is_resolved is False
        assert conflict.ai_analysis is None
        assert conflict.resolved_content is None
    
    def test_conflict_update_timestamp(self):
        """Test conflict timestamp update."""
        conflict = Conflict(
            repository_id=uuid4(),
            file_path="test.py"
        )
        original_updated = conflict.updated_at
        
        conflict.update_timestamp()
        
        assert conflict.updated_at >= original_updated


class TestMergeAttempt:
    def test_create_merge_attempt(self):
        """Test merge attempt entity creation."""
        merge = MergeAttempt(
            repository_id=uuid4(),
            source_branch="feature",
            target_branch="main"
        )
        
        assert merge.source_branch == "feature"
        assert merge.target_branch == "main"
        assert merge.status == MergeStatus.PENDING
        assert merge.action == MergeAction.NONE
        assert merge.resolved_files == 0
        assert merge.conflict_files == 0
        assert merge.commit_sha is None
    
    def test_merge_mark_completed(self):
        """Test marking merge as completed."""
        merge = MergeAttempt(
            repository_id=uuid4(),
            source_branch="feature",
            target_branch="main"
        )
        
        merge.mark_completed("abc123def456")
        
        assert merge.status == MergeStatus.COMPLETED
        assert merge.commit_sha == "abc123def456"
        assert merge.completed_at is not None
    
    def test_merge_mark_failed(self):
        """Test marking merge as failed."""
        merge = MergeAttempt(
            repository_id=uuid4(),
            source_branch="feature",
            target_branch="main"
        )
        
        merge.mark_failed("Merge conflict not resolved")
        
        assert merge.status == MergeStatus.FAILED
        assert merge.error_message == "Merge conflict not resolved"
        assert merge.completed_at is not None

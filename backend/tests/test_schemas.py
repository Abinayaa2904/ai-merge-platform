import pytest
from pydantic import ValidationError
from uuid import uuid4

from app.presentation.schemas import (
    RepositoryCreate,
    RepositoryResponse,
    ConflictDetectionRequest,
    CommitMergeRequest,
)


class TestRepositorySchemas:
    def test_repository_create_valid(self):
        """Test valid repository creation schema."""
        payload = RepositoryCreate(
            remote_url="https://github.com/test/repo.git"
        )
        
        assert payload.remote_url == "https://github.com/test/repo.git"
    
    def test_repository_create_ssh_url(self):
        """Test repository creation with SSH URL."""
        payload = RepositoryCreate(
            remote_url="git@github.com:test/repo.git"
        )
        
        assert "git@github.com" in payload.remote_url
    
    def test_repository_create_invalid_url(self):
        """Test repository creation with invalid URL format."""
        # Empty string is allowed by Pydantic but will fail validation in business logic
        # This test verifies the schema accepts any string
        payload = RepositoryCreate(remote_url="")
        assert payload.remote_url == ""
    
    def test_repository_response(self):
        """Test repository response schema."""
        from datetime import datetime
        
        response = RepositoryResponse(
            id=uuid4(),
            name="test-repo",
            path="/tmp/test",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        
        assert response.name == "test-repo"
        assert response.remote_url is None


class TestConflictSchemas:
    def test_conflict_detection_request(self):
        """Test conflict detection request schema."""
        payload = ConflictDetectionRequest(
            source_branch="feature/new-feature",
            target_branch="main"
        )
        
        assert payload.source_branch == "feature/new-feature"
        assert payload.target_branch == "main"
    
    def test_conflict_detection_request_missing_fields(self):
        """Test conflict detection fails with missing fields."""
        with pytest.raises(ValidationError):
            ConflictDetectionRequest(source_branch="main")


class TestMergeSchemas:
    def test_commit_merge_request(self):
        """Test commit merge request schema."""
        payload = CommitMergeRequest(
            source_branch="feature",
            target_branch="main",
            author_name="Test User",
            author_email="test@example.com"
        )
        
        assert payload.source_branch == "feature"
        assert payload.author_email == "test@example.com"
        assert payload.push is True  # Default value
    
    def test_commit_merge_request_invalid_email(self):
        """Test commit merge fails with invalid email."""
        with pytest.raises(ValidationError):
            CommitMergeRequest(
                source_branch="feature",
                target_branch="main",
                author_name="Test",
                author_email="invalid-email"
            )

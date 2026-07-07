import pytest
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

from app.application.use_cases import (
    UploadRepositoryUseCase,
    DetectConflictsUseCase,
    AnalyzeConflictUseCase,
    GenerateMergeUseCase,
    CommitMergeUseCase,
)
from app.application.interfaces import (
    IRepositoryService,
    IGitService,
    IAIAnalysisService,
    ConflictAnalysis,
    MergeSuggestion,
)
from app.domain.entities import Repository


class TestUploadRepositoryUseCase:
    @pytest.mark.asyncio
    async def test_upload_repository_success(self):
        """Test successful repository upload."""
        mock_service = AsyncMock(spec=IRepositoryService)
        expected_repo = Repository(
            name="test-repo",
            path="/tmp/test",
            remote_url="https://github.com/test/repo.git"
        )
        mock_service.clone_repository.return_value = expected_repo
        
        use_case = UploadRepositoryUseCase(mock_service)
        result = await use_case.execute("https://github.com/test/repo.git")
        
        assert result.name == "test-repo"
        assert result.remote_url == "https://github.com/test/repo.git"
        mock_service.clone_repository.assert_called_once()


class TestDetectConflictsUseCase:
    @pytest.mark.asyncio
    async def test_detect_conflicts_success(self):
        """Test successful conflict detection."""
        from app.application.interfaces import ConflictInfo
        
        mock_service = AsyncMock(spec=IGitService)
        mock_service.detect_conflicts.return_value = [
            ConflictInfo(
                file_path="src/main.py",
                base_content="base",
                ours_content="ours",
                theirs_content="theirs"
            )
        ]
        
        use_case = DetectConflictsUseCase(mock_service)
        result = await use_case.execute(
            repo_id=uuid4(),
            source_branch="feature",
            target_branch="main"
        )
        
        assert result.source_branch == "feature"
        assert result.target_branch == "main"
        assert result.total_conflicts == 1
        assert len(result.conflicts) == 1
        assert result.conflicts[0].file_path == "src/main.py"
    
    @pytest.mark.asyncio
    async def test_detect_no_conflicts(self):
        """Test when no conflicts exist."""
        mock_service = AsyncMock(spec=IGitService)
        mock_service.detect_conflicts.return_value = []
        
        use_case = DetectConflictsUseCase(mock_service)
        result = await use_case.execute(
            repo_id=uuid4(),
            source_branch="feature",
            target_branch="main"
        )
        
        assert result.total_conflicts == 0
        assert len(result.conflicts) == 0


class TestAnalyzeConflictUseCase:
    @pytest.mark.asyncio
    async def test_analyze_conflict_success(self):
        """Test successful conflict analysis."""
        mock_service = AsyncMock(spec=IAIAnalysisService)
        expected_analysis = ConflictAnalysis(
            explanation="Both changes modify the same function",
            why_conflict="Different implementations of the same feature",
            semantic_difference="Function signature changed",
            suggested_resolution="Combine both implementations",
            confidence=0.9
        )
        mock_service.analyze_conflict.return_value = expected_analysis
        
        use_case = AnalyzeConflictUseCase(mock_service)
        result = await use_case.execute(
            file_path="src/main.py",
            base_content="original",
            ours_content="our version",
            theirs_content="their version"
        )
        
        assert result.file_path == "src/main.py"
        assert result.analysis.confidence == 0.9
        assert "Both changes" in result.analysis.explanation


class TestGenerateMergeUseCase:
    @pytest.mark.asyncio
    async def test_generate_merge_success(self):
        """Test successful merge suggestion generation."""
        mock_git = AsyncMock(spec=IGitService)
        mock_ai = AsyncMock(spec=IAIAnalysisService)
        
        expected_suggestion = MergeSuggestion(
            resolved_content="merged content",
            explanation="Combined both changes",
            changes_made=["Added feature", "Fixed bug"],
            confidence=0.85
        )
        mock_ai.generate_merge_suggestion.return_value = expected_suggestion
        
        use_case = GenerateMergeUseCase(mock_git, mock_ai)
        result = await use_case.execute(
            repo_id=uuid4(),
            file_path="src/main.py",
            base_content="original",
            ours_content="our version",
            theirs_content="their version"
        )
        
        assert result.success is True
        assert result.suggestion.resolved_content == "merged content"
        assert result.suggestion.confidence == 0.85
    
    @pytest.mark.asyncio
    async def test_generate_merge_failure(self):
        """Test merge suggestion generation failure."""
        mock_git = AsyncMock(spec=IGitService)
        mock_ai = AsyncMock(spec=IAIAnalysisService)
        mock_ai.generate_merge_suggestion.side_effect = Exception("AI service error")
        
        use_case = GenerateMergeUseCase(mock_git, mock_ai)
        result = await use_case.execute(
            repo_id=uuid4(),
            file_path="src/main.py",
            base_content="original",
            ours_content="our version",
            theirs_content="their version"
        )
        
        assert result.success is False
        assert "AI service error" in result.error


class TestCommitMergeUseCase:
    @pytest.mark.asyncio
    async def test_commit_merge_success(self):
        """Test successful merge commit."""
        mock_service = AsyncMock(spec=IRepositoryService)
        mock_service.commit_merge.return_value = "abc123"
        
        use_case = CommitMergeUseCase(mock_service)
        result = await use_case.execute(
            repo_id=uuid4(),
            source_branch="feature",
            target_branch="main",
            author_name="Test User",
            author_email="test@example.com"
        )
        
        assert result.success is True
        assert result.commit_sha == "abc123"
        mock_service.push_changes.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_commit_merge_no_push(self):
        """Test commit without push."""
        mock_service = AsyncMock(spec=IRepositoryService)
        mock_service.commit_merge.return_value = "abc123"
        
        use_case = CommitMergeUseCase(mock_service)
        result = await use_case.execute(
            repo_id=uuid4(),
            source_branch="feature",
            target_branch="main",
            author_name="Test User",
            author_email="test@example.com",
            push=False
        )
        
        assert result.success is True
        mock_service.push_changes.assert_not_called()

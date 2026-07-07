from typing import Annotated
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database import get_db
from app.infrastructure.services import GitService, AIAnalysisService, RepositoryService
from app.application.interfaces import IGitService, IAIAnalysisService, IRepositoryService
from app.application.use_cases import (
    UploadRepositoryUseCase,
    DetectConflictsUseCase,
    AnalyzeConflictUseCase,
    GenerateMergeUseCase,
    CommitMergeUseCase,
)


# Database dependency
async def get_database() -> AsyncSession:
    async for session in get_db():
        yield session


# Service dependencies
def get_git_service() -> IGitService:
    return GitService()


def get_ai_service() -> IAIAnalysisService:
    return AIAnalysisService()


def get_repo_service() -> IRepositoryService:
    return RepositoryService()


# Use case dependencies
def get_upload_repository_use_case(
    repo_service: Annotated[IRepositoryService, Depends(get_repo_service)]
) -> UploadRepositoryUseCase:
    return UploadRepositoryUseCase(repo_service)


def get_detect_conflicts_use_case(
    git_service: Annotated[IGitService, Depends(get_git_service)]
) -> DetectConflictsUseCase:
    return DetectConflictsUseCase(git_service)


def get_analyze_conflict_use_case(
    ai_service: Annotated[IAIAnalysisService, Depends(get_ai_service)]
) -> AnalyzeConflictUseCase:
    return AnalyzeConflictUseCase(ai_service)


def get_generate_merge_use_case(
    git_service: Annotated[IGitService, Depends(get_git_service)],
    ai_service: Annotated[IAIAnalysisService, Depends(get_ai_service)]
) -> GenerateMergeUseCase:
    return GenerateMergeUseCase(git_service, ai_service)


def get_commit_merge_use_case(
    repo_service: Annotated[IRepositoryService, Depends(get_repo_service)]
) -> CommitMergeUseCase:
    return CommitMergeUseCase(repo_service)


# Type aliases for cleaner route signatures
DatabaseDep = Annotated[AsyncSession, Depends(get_database)]
GitServiceDep = Annotated[IGitService, Depends(get_git_service)]
AIServiceDep = Annotated[IAIAnalysisService, Depends(get_ai_service)]
RepoServiceDep = Annotated[IRepositoryService, Depends(get_repo_service)]

UploadRepoUseCaseDep = Annotated[UploadRepositoryUseCase, Depends(get_upload_repository_use_case)]
DetectConflictsUseCaseDep = Annotated[DetectConflictsUseCase, Depends(get_detect_conflicts_use_case)]
AnalyzeConflictUseCaseDep = Annotated[AnalyzeConflictUseCase, Depends(get_analyze_conflict_use_case)]
GenerateMergeUseCaseDep = Annotated[GenerateMergeUseCase, Depends(get_generate_merge_use_case)]
CommitMergeUseCaseDep = Annotated[CommitMergeUseCase, Depends(get_commit_merge_use_case)]

from fastapi import APIRouter, status
from uuid import UUID

from app.presentation.schemas import (
    ConflictDetectionRequest,
    ConflictDetectionResponse,
    ConflictInfoResponse,
    ConflictAnalysisResponse,
    MergeSuggestionResponse,
    ConflictUpdateRequest,
    ConflictResponse,
)
from app.api.deps import (
    DetectConflictsUseCaseDep,
    AnalyzeConflictUseCaseDep,
    GenerateMergeUseCaseDep,
    GitServiceDep,
)

router = APIRouter(prefix="/repositories/{repo_id}/conflicts", tags=["Conflicts"])


@router.post("/detect", response_model=ConflictDetectionResponse)
async def detect_conflicts(
    repo_id: UUID,
    payload: ConflictDetectionRequest,
    use_case: DetectConflictsUseCaseDep,
):
    """Detect merge conflicts between two branches.
    
    This will attempt a merge and identify all conflicting files.
    """
    result = await use_case.execute(
        repo_id=repo_id,
        source_branch=payload.source_branch,
        target_branch=payload.target_branch,
    )
    
    return ConflictDetectionResponse(
        source_branch=result.source_branch,
        target_branch=result.target_branch,
        conflicts=[
            ConflictInfoResponse(
                file_path=c.file_path,
                base_content=c.base_content,
                ours_content=c.ours_content,
                theirs_content=c.theirs_content,
            )
            for c in result.conflicts
        ],
        total_conflicts=result.total_conflicts,
    )


@router.post("/analyze/{file_path:path}", response_model=ConflictAnalysisResponse)
async def analyze_conflict(
    repo_id: UUID,
    file_path: str,
    base_content: str | None = None,
    ours_content: str | None = None,
    theirs_content: str | None = None,
    language: str | None = None,
    use_case: AnalyzeConflictUseCaseDep = None,
):
    """Analyze a specific conflict file using AI.
    
    Returns detailed analysis of why the conflict occurred and
    how it might be resolved.
    """
    if use_case is None:
        from app.api.deps import get_analyze_conflict_use_case
        use_case = get_analyze_conflict_use_case()
    
    result = await use_case.execute(
        file_path=file_path,
        base_content=base_content,
        ours_content=ours_content,
        theirs_content=theirs_content,
        language=language,
    )
    
    return ConflictAnalysisResponse(
        file_path=result.file_path,
        explanation=result.analysis.explanation,
        why_conflict=result.analysis.why_conflict,
        semantic_difference=result.analysis.semantic_difference,
        suggested_resolution=result.analysis.suggested_resolution,
        confidence=result.analysis.confidence,
    )


@router.post("/resolve/{file_path:path}", response_model=MergeSuggestionResponse)
async def resolve_conflict(
    repo_id: UUID,
    file_path: str,
    base_content: str | None = None,
    ours_content: str | None = None,
    theirs_content: str | None = None,
    language: str | None = None,
    use_case: GenerateMergeUseCaseDep = None,
):
    """Generate a merge suggestion for a conflicted file using AI.
    
    Returns the suggested merged content along with an explanation.
    """
    if use_case is None:
        from app.api.deps import get_generate_merge_use_case
        use_case = get_generate_merge_use_case()
    
    result = await use_case.execute(
        repo_id=repo_id,
        file_path=file_path,
        base_content=base_content,
        ours_content=ours_content,
        theirs_content=theirs_content,
        language=language,
    )
    
    if not result.success:
        from app.core.exceptions import AIAnalysisException
        raise AIAnalysisException(result.error or "Unknown error")
    
    return MergeSuggestionResponse(
        file_path=result.file_path,
        resolved_content=result.suggestion.resolved_content,
        explanation=result.suggestion.explanation,
        changes_made=result.suggestion.changes_made,
        confidence=result.suggestion.confidence,
    )


@router.post("/apply/{file_path:path}")
async def apply_resolved_content(
    repo_id: UUID,
    file_path: str,
    payload: ConflictUpdateRequest,
    use_case: GenerateMergeUseCaseDep,
):
    """Apply resolved content to a file and stage it for commit."""
    await use_case.apply_merge(
        repo_id=repo_id,
        file_path=file_path,
        resolved_content=payload.resolved_content,
    )
    
    return {"message": f"Applied resolved content to {file_path}"}


@router.get("/diff/{file_path:path}")
async def get_file_diff(
    repo_id: UUID,
    file_path: str,
    source_branch: str,
    target_branch: str,
    git_service: GitServiceDep,
):
    """Get the diff for a specific file between two branches."""
    diff = await git_service.get_file_diff(
        repo_id=repo_id,
        file_path=file_path,
        source_branch=source_branch,
        target_branch=target_branch,
    )
    
    return {
        "file_path": diff.file_path,
        "old_content": diff.old_content,
        "new_content": diff.new_content,
        "status": diff.status,
    }

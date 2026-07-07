from fastapi import APIRouter, status
from uuid import UUID

from app.presentation.schemas import (
    CommitMergeRequest,
    CommitMergeResponse,
)
from app.api.deps import CommitMergeUseCaseDep

router = APIRouter(prefix="/repositories/{repo_id}/merges", tags=["Merges"])


@router.post("/commit", response_model=CommitMergeResponse)
async def commit_merge(
    repo_id: UUID,
    payload: CommitMergeRequest,
    use_case: CommitMergeUseCaseDep,
):
    """Commit the merge changes.
    
    This will create a merge commit and optionally push to remote.
    """
    result = await use_case.execute(
        repo_id=repo_id,
        source_branch=payload.source_branch,
        target_branch=payload.target_branch,
        author_name=payload.author_name,
        author_email=payload.author_email,
        push=payload.push,
    )
    
    return CommitMergeResponse(
        success=result.success,
        commit_sha=result.commit_sha,
        error=result.error,
    )


@router.post("/abort")
async def abort_merge(
    repo_id: UUID,
    git_service,
):
    """Abort an in-progress merge.
    
    This will revert any uncommitted merge changes.
    """
    from app.api.deps import GitServiceDep
    from app.core.exceptions import GitOperationException
    
    if git_service is None:
        git_service = GitServiceDep()
    
    try:
        await git_service.abort_merge(repo_id)
        return {"message": "Merge aborted successfully"}
    except Exception as e:
        raise GitOperationException(str(e))

from fastapi import APIRouter, status
from uuid import UUID

from app.presentation.schemas import (
    RepositoryCreate,
    RepositoryResponse,
    BranchResponse,
    BranchListResponse,
)
from app.api.deps import RepoServiceDep, UploadRepoUseCaseDep, DatabaseDep
from app.infrastructure.database.models import RepositoryModel

router = APIRouter(prefix="/repositories", tags=["Repositories"])


@router.post("", response_model=RepositoryResponse, status_code=status.HTTP_201_CREATED)
async def upload_repository(
    payload: RepositoryCreate,
    use_case: UploadRepoUseCaseDep,
):
    """Upload/clone a git repository.
    
    Provide a git remote URL (HTTPS or SSH) to clone the repository.
    """
    repository = await use_case.execute(payload.remote_url)
    
    return RepositoryResponse(
        id=repository.id,
        name=repository.name,
        path=repository.path,
        remote_url=repository.remote_url,
        created_at=repository.created_at,
        updated_at=repository.updated_at,
        last_branch=repository.last_branch,
        last_target_branch=repository.last_target_branch,
    )


@router.get("/{repo_id}", response_model=RepositoryResponse)
async def get_repository(
    repo_id: UUID,
    repo_service: RepoServiceDep,
):
    """Get repository details by ID."""
    repository = await repo_service.get_repository(repo_id)
    
    if not repository:
        from app.core.exceptions import RepositoryNotFoundException
        raise RepositoryNotFoundException(str(repo_id))
    
    return RepositoryResponse(
        id=repository.id,
        name=repository.name,
        path=repository.path,
        remote_url=repository.remote_url,
        created_at=repository.created_at,
        updated_at=repository.updated_at,
        last_branch=repository.last_branch,
        last_target_branch=repository.last_target_branch,
    )


@router.delete("/{repo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_repository(
    repo_id: UUID,
    repo_service: RepoServiceDep,
):
    """Delete a repository from local storage."""
    await repo_service.delete_repository(repo_id)


@router.get("/{repo_id}/branches", response_model=BranchListResponse)
async def list_branches(
    repo_id: UUID,
    repo_service: RepoServiceDep,
):
    """List all branches in the repository."""
    branches = await repo_service.list_branches(repo_id)
    
    current_branch = next((b.name for b in branches if b.is_head), "main")
    
    return BranchListResponse(
        branches=[
            BranchResponse(
                name=b.name,
                is_head=b.is_head,
                last_commit_sha=b.last_commit_sha,
                last_commit_message=b.last_commit_message,
                author=b.author,
            )
            for b in branches
        ],
        current_branch=current_branch,
    )


@router.post("/{repo_id}/checkout")
async def checkout_branch(
    repo_id: UUID,
    branch_name: str,
    repo_service: RepoServiceDep,
):
    """Checkout a specific branch."""
    await repo_service.checkout_branch(repo_id, branch_name)
    
    return {"message": f"Checked out branch: {branch_name}"}

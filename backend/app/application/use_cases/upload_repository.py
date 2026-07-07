from uuid import UUID
from app.domain.entities import Repository
from app.application.interfaces import IRepositoryService


class UploadRepositoryUseCase:
    def __init__(self, repo_service: IRepositoryService):
        self._repo_service = repo_service
    
    async def execute(self, remote_url: str) -> Repository:
        """
        Upload/clone a git repository.
        
        Args:
            remote_url: Git remote URL (https or ssh)
            
        Returns:
            The created Repository entity
        """
        from uuid import uuid4
        repo_id = uuid4()
        return await self._repo_service.clone_repository(repo_id, remote_url)

from uuid import UUID
from datetime import datetime
from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities import Repository
from app.infrastructure.database.models import RepositoryModel


class RepositoryRepository:
    def __init__(self, session: AsyncSession):
        self._session = session
    
    async def create(self, repository: Repository) -> Repository:
        """Create a new repository record."""
        model = RepositoryModel(
            id=repository.id,
            name=repository.name,
            path=repository.path,
            remote_url=repository.remote_url,
            created_at=repository.created_at,
            updated_at=repository.updated_at,
            last_branch=repository.last_branch,
            last_target_branch=repository.last_target_branch,
        )
        
        self._session.add(model)
        await self._session.commit()
        await self._session.refresh(model)
        
        return self._to_entity(model)
    
    async def get_by_id(self, repo_id: UUID) -> Optional[Repository]:
        """Get repository by ID."""
        result = await self._session.execute(
            select(RepositoryModel).where(RepositoryModel.id == repo_id)
        )
        model = result.scalar_one_or_none()
        
        if model:
            return self._to_entity(model)
        return None
    
    async def get_by_path(self, path: str) -> Optional[Repository]:
        """Get repository by path."""
        result = await self._session.execute(
            select(RepositoryModel).where(RepositoryModel.path == path)
        )
        model = result.scalar_one_or_none()
        
        if model:
            return self._to_entity(model)
        return None
    
    async def update(self, repository: Repository) -> Repository:
        """Update repository."""
        result = await self._session.execute(
            select(RepositoryModel).where(RepositoryModel.id == repository.id)
        )
        model = result.scalar_one_or_none()
        
        if model:
            model.name = repository.name
            model.remote_url = repository.remote_url
            model.updated_at = datetime.utcnow()
            model.last_branch = repository.last_branch
            model.last_target_branch = repository.last_target_branch
            
            await self._session.commit()
            await self._session.refresh(model)
            
            return self._to_entity(model)
        
        return repository
    
    async def delete(self, repo_id: UUID) -> bool:
        """Delete repository."""
        result = await self._session.execute(
            select(RepositoryModel).where(RepositoryModel.id == repo_id)
        )
        model = result.scalar_one_or_none()
        
        if model:
            await self._session.delete(model)
            await self._session.commit()
            return True
        
        return False
    
    async def list_all(self) -> list[Repository]:
        """List all repositories."""
        result = await self._session.execute(
            select(RepositoryModel).order_by(RepositoryModel.updated_at.desc())
        )
        models = result.scalars().all()
        
        return [self._to_entity(m) for m in models]
    
    def _to_entity(self, model: RepositoryModel) -> Repository:
        """Convert database model to domain entity."""
        return Repository(
            id=model.id,
            name=model.name,
            path=model.path,
            remote_url=model.remote_url,
            created_at=model.created_at,
            updated_at=model.updated_at,
            last_branch=model.last_branch,
            last_target_branch=model.last_target_branch,
        )

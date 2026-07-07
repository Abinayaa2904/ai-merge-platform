from fastapi import APIRouter

from .repositories import router as repositories_router
from .conflicts import router as conflicts_router
from .merges import router as merges_router

api_router = APIRouter()

api_router.include_router(repositories_router)
api_router.include_router(conflicts_router)
api_router.include_router(merges_router)

__all__ = ["api_router"]

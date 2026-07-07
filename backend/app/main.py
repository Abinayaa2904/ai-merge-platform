from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.exceptions import AppException
from app.infrastructure.database import init_db
from app.presentation.middleware import ErrorHandlerMiddleware
from app.api.routes import api_router

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    await init_db()
    yield
    # Shutdown


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title=settings.app_name,
        description="Enterprise-grade AI-powered merge conflict resolution platform",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Add error handling middleware
    app.add_middleware(ErrorHandlerMiddleware)
    
    # Include API routes
    app.include_router(api_router, prefix=settings.api_prefix)
    
    # Health check endpoint
    @app.get("/health")
    async def health_check():
        return {"status": "healthy", "app": settings.app_name}
    
    # Root endpoint
    @app.get("/")
    async def root():
        return {
            "message": "Welcome to AI Merge Conflict Resolution Platform",
            "docs": "/docs",
            "health": "/health",
        }
    
    return app


app = create_app()

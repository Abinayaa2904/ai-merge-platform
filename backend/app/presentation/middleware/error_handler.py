from fastapi import Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
import traceback

from app.core.exceptions import (
    AppException,
    RepositoryNotFoundException,
    BranchNotFoundException,
    ConflictNotFoundException,
    MergeNotFoundException,
    GitOperationException,
    InvalidRepositoryException,
    AIAnalysisException,
    NoConflictsException,
    AuthenticationException,
)


class ErrorHandlerMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        try:
            response = await call_next(request)
            return response
        except Exception as e:
            return handle_exception(e)


def handle_exception(exception: Exception) -> JSONResponse:
    """Handle exceptions and return appropriate JSON responses."""
    
    if isinstance(exception, RepositoryNotFoundException):
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "error": "Repository not found",
                "message": exception.message,
                "details": exception.details
            }
        )
    
    if isinstance(exception, BranchNotFoundException):
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "error": "Branch not found",
                "message": exception.message,
                "details": exception.details
            }
        )
    
    if isinstance(exception, ConflictNotFoundException):
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "error": "Conflict not found",
                "message": exception.message,
                "details": exception.details
            }
        )
    
    if isinstance(exception, MergeNotFoundException):
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "error": "Merge not found",
                "message": exception.message,
                "details": exception.details
            }
        )
    
    if isinstance(exception, InvalidRepositoryException):
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "error": "Invalid repository",
                "message": exception.message,
                "details": exception.details
            }
        )
    
    if isinstance(exception, GitOperationException):
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": "Git operation failed",
                "message": exception.message,
                "details": exception.details
            }
        )
    
    if isinstance(exception, AIAnalysisException):
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": "AI analysis failed",
                "message": exception.message,
                "details": exception.details
            }
        )
    
    if isinstance(exception, NoConflictsException):
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "message": exception.message,
                "conflicts": []
            }
        )
    
    if isinstance(exception, AuthenticationException):
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={
                "error": "Authentication required",
                "message": exception.message
            }
        )
    
    if isinstance(exception, AppException):
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "error": "Application error",
                "message": exception.message,
                "details": exception.details
            }
        )
    
    # Generic error handling
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal server error",
            "message": str(exception),
            "traceback": traceback.format_exc()
        }
    )

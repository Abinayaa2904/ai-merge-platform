from typing import Any, Optional


class AppException(Exception):
    def __init__(self, message: str, details: Optional[dict[str, Any]] = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class RepositoryNotFoundException(AppException):
    def __init__(self, repo_id: str):
        super().__init__(
            message=f"Repository with id '{repo_id}' not found",
            details={"repo_id": repo_id}
        )


class BranchNotFoundException(AppException):
    def __init__(self, branch_name: str):
        super().__init__(
            message=f"Branch '{branch_name}' not found",
            details={"branch_name": branch_name}
        )


class ConflictNotFoundException(AppException):
    def __init__(self, conflict_id: str):
        super().__init__(
            message=f"Conflict with id '{conflict_id}' not found",
            details={"conflict_id": conflict_id}
        )


class MergeNotFoundException(AppException):
    def __init__(self, merge_id: str):
        super().__init__(
            message=f"Merge with id '{merge_id}' not found",
            details={"merge_id": merge_id}
        )


class GitOperationException(AppException):
    def __init__(self, message: str, details: Optional[dict[str, Any]] = None):
        super().__init__(message=f"Git operation failed: {message}", details=details)


class InvalidRepositoryException(AppException):
    def __init__(self, message: str):
        super().__init__(message=f"Invalid repository: {message}")


class AIAnalysisException(AppException):
    def __init__(self, message: str, details: Optional[dict[str, Any]] = None):
        super().__init__(message=f"AI analysis failed: {message}", details=details)


class NoConflictsException(AppException):
    def __init__(self):
        super().__init__(message="No merge conflicts found between the specified branches")


class AuthenticationException(AppException):
    def __init__(self, message: str = "Authentication required"):
        super().__init__(message=message)

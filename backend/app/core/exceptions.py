from fastapi import HTTPException, status


class AppException(HTTPException):
    """Base application HTTP exception with structured detail."""

    def __init__(
        self,
        status_code: int,
        detail: str,
        error_code: str = "APPLICATION_ERROR",
    ) -> None:
        super().__init__(status_code=status_code, detail=detail)
        self.error_code = error_code


class ConflictException(AppException):
    """Raised when optimistic locking detects a stale version conflict."""

    def __init__(self, detail: str = "Task was modified by another user. Please refresh and retry.") -> None:
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=detail,
            error_code="VERSION_CONFLICT",
        )

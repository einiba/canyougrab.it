"""Custom exceptions for the canyougrab.it API client."""

from typing import Optional


class CanYouGrabItError(Exception):
    """Base exception for all canyougrabit errors."""

    def __init__(self, message: str, status_code: Optional[int] = None):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class AuthenticationError(CanYouGrabItError):
    """Raised when the API key is missing, invalid, or revoked (401)."""

    pass


class RateLimitError(CanYouGrabItError):
    """Raised when per-minute rate limit is exceeded (429).

    Attributes:
        retry_after_seconds: Seconds to wait before retrying.
    """

    def __init__(self, message: str, retry_after_seconds: Optional[int] = None):
        self.retry_after_seconds = retry_after_seconds
        super().__init__(message, status_code=429)


class QuotaExceededError(CanYouGrabItError):
    """Raised when the monthly lookup quota is exceeded (429).

    Attributes:
        monthly_lookups: Number of lookups used this month.
        monthly_limit: Maximum lookups allowed by the plan.
    """

    def __init__(
        self,
        message: str,
        monthly_lookups: Optional[int] = None,
        monthly_limit: Optional[int] = None,
    ):
        self.monthly_lookups = monthly_lookups
        self.monthly_limit = monthly_limit
        super().__init__(message, status_code=429)


class ValidationError(CanYouGrabItError):
    """Raised when the request body is invalid (400 or 422)."""

    pass


class TimeoutError(CanYouGrabItError):
    """Raised when processing exceeds the 45-second server timeout (504)."""

    pass


class ServiceUnavailableError(CanYouGrabItError):
    """Raised when the API is temporarily unavailable (503)."""

    pass

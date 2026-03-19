"""
canyougrabit — Python wrapper for the canyougrab.it bulk domain availability API.

Check up to 100 domains for availability in a single API call using
real-time DNS + WHOIS lookups.

Usage:
    from canyougrabit import CanYouGrabIt

    client = CanYouGrabIt("cyg_your_api_key")
    results = client.check_bulk(["example.com", "my-startup.io"])

    for r in results:
        print(f"{r.domain}: {'available' if r.available else 'taken'}")

Get your free API key at https://canyougrab.it
"""

from .client import CanYouGrabIt
from .models import DomainResult, Registration, BulkCheckResponse, UsageInfo
from .exceptions import (
    CanYouGrabItError,
    AuthenticationError,
    RateLimitError,
    QuotaExceededError,
    ValidationError,
    TimeoutError,
    ServiceUnavailableError,
)

__version__ = "0.1.0"
__all__ = [
    "CanYouGrabIt",
    "DomainResult",
    "Registration",
    "BulkCheckResponse",
    "UsageInfo",
    "CanYouGrabItError",
    "AuthenticationError",
    "RateLimitError",
    "QuotaExceededError",
    "ValidationError",
    "TimeoutError",
    "ServiceUnavailableError",
]

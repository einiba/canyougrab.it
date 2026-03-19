"""
Main client for the canyougrab.it bulk domain availability API.

Usage:
    from canyougrabit import CanYouGrabIt

    client = CanYouGrabIt("cyg_your_api_key")
    results = client.check_bulk(["example.com", "startup.io", "mybrand.dev"])

    for r in results:
        status = "available" if r.available else "taken" if r.available is False else "unknown"
        print(f"{r.domain}: {status} (confidence: {r.confidence})")

Get your free API key at https://canyougrab.it
"""

import requests
from typing import List, Optional

from .models import DomainResult, BulkCheckResponse, UsageInfo
from .exceptions import (
    CanYouGrabItError,
    AuthenticationError,
    RateLimitError,
    QuotaExceededError,
    ValidationError,
    TimeoutError,
    ServiceUnavailableError,
)


class CanYouGrabIt:
    """Python client for the canyougrab.it bulk domain availability API.

    Check up to 100 domains for availability in a single API call.
    Uses real-time DNS + WHOIS lookups for accurate, structured results.

    Args:
        api_key: Your canyougrab.it API key (starts with ``cyg_``).
            Get one free at https://canyougrab.it
        base_url: API base URL. Override for testing only.
        timeout: Request timeout in seconds (default 60, server timeout is 45s).
    """

    BASE_URL = "https://api.canyougrab.it"

    def __init__(
        self,
        api_key: str,
        base_url: Optional[str] = None,
        timeout: int = 60,
    ):
        self.api_key = api_key
        self.base_url = (base_url or self.BASE_URL).rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            }
        )

    def check_bulk(
        self, domains: List[str], verbose: bool = False
    ) -> BulkCheckResponse:
        """Check availability of up to 100 domains in a single request.

        Args:
            domains: List of domain names to check (max 100, or 30 on the free plan).
            verbose: If True, include job_id, queued_at, and completed_at in the response.

        Returns:
            A BulkCheckResponse containing a list of DomainResult objects.

        Raises:
            ValueError: If more than 100 domains are provided.
            AuthenticationError: If the API key is invalid or missing.
            RateLimitError: If the per-minute rate limit is exceeded.
            QuotaExceededError: If the monthly quota is exceeded.
            ValidationError: If the request body is invalid.
            TimeoutError: If processing exceeds the server timeout.
            ServiceUnavailableError: If the API is temporarily down.
        """
        if len(domains) > 100:
            raise ValueError("Maximum 100 domains per request")

        params = {}
        if verbose:
            params["verbose"] = "true"

        response = self.session.post(
            f"{self.base_url}/api/check/bulk",
            json={"domains": domains},
            params=params,
            timeout=self.timeout,
        )

        if response.status_code != 200:
            self._handle_error(response)

        return BulkCheckResponse.from_dict(response.json())

    def check(self, domain: str, verbose: bool = False) -> DomainResult:
        """Check availability of a single domain.

        Args:
            domain: The domain name to check (e.g. "example.com").
            verbose: If True, include extra metadata in the response.

        Returns:
            A DomainResult for the domain.
        """
        result = self.check_bulk([domain], verbose=verbose)
        return result.results[0]

    def is_available(self, domain: str) -> bool:
        """Check if a domain is available for registration.

        Args:
            domain: The domain name to check.

        Returns:
            True if the domain is available, False otherwise.
            Returns False when availability cannot be determined.
        """
        result = self.check(domain)
        return result.available is True

    def usage(self) -> UsageInfo:
        """Get current account usage information.

        Returns:
            A UsageInfo object with plan details and lookup counts.
        """
        response = self.session.get(
            f"{self.base_url}/api/account/usage",
            timeout=self.timeout,
        )

        if response.status_code != 200:
            self._handle_error(response)

        return UsageInfo.from_dict(response.json())

    def _handle_error(self, response: requests.Response) -> None:
        """Parse API error responses and raise the appropriate exception."""
        status = response.status_code

        try:
            body = response.json()
        except ValueError:
            raise CanYouGrabItError(
                f"API returned {status}: {response.text}", status_code=status
            )

        error_msg = body.get("error") or body.get("detail") or body.get("message", "")
        if isinstance(error_msg, list):
            error_msg = str(error_msg)

        if status == 401:
            raise AuthenticationError(str(error_msg), status_code=401)

        if status == 429:
            if "quota" in str(error_msg).lower() or "monthly" in str(error_msg).lower():
                usage = body.get("usage", {})
                raise QuotaExceededError(
                    str(body.get("message", error_msg)),
                    monthly_lookups=usage.get("monthly_lookups"),
                    monthly_limit=usage.get("monthly_limit"),
                )
            raise RateLimitError(
                str(body.get("message", error_msg)),
                retry_after_seconds=body.get("retry_after_seconds"),
            )

        if status in (400, 422):
            raise ValidationError(str(error_msg), status_code=status)

        if status == 504:
            raise TimeoutError(
                body.get("message", "Processing timeout"), status_code=504
            )

        if status == 503:
            raise ServiceUnavailableError(
                body.get("error", "Service temporarily unavailable"),
                status_code=503,
            )

        raise CanYouGrabItError(str(error_msg), status_code=status)

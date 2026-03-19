"""Response models for the canyougrab.it API."""

from dataclasses import dataclass
from typing import Optional, List


@dataclass
class Registration:
    """WHOIS registration details for a taken domain."""

    registrar: Optional[str] = None
    created_at: Optional[str] = None
    expires_at: Optional[str] = None
    updated_at: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Optional[dict]) -> Optional["Registration"]:
        if data is None:
            return None
        return cls(
            registrar=data.get("registrar"),
            created_at=data.get("created_at"),
            expires_at=data.get("expires_at"),
            updated_at=data.get("updated_at"),
        )


@dataclass
class DomainResult:
    """Result of a domain availability check.

    Attributes:
        domain: The domain that was checked.
        available: True if registrable, False if registered, None if indeterminate.
        confidence: "high", "medium", or "low" — indicates result reliability.
        tld: The extracted top-level domain.
        source: How the result was obtained — "dns", "whois", or "cache".
        checked_at: ISO 8601 timestamp of when the data was gathered.
        cache_age_seconds: 0 means a fresh lookup was performed.
        registration: WHOIS registration details (present for taken domains).
        error: Present only when available is None (e.g. "dns_servfail").
    """

    domain: str
    available: Optional[bool]
    confidence: str
    tld: str
    source: str
    checked_at: str
    cache_age_seconds: int
    registration: Optional[Registration] = None
    error: Optional[str] = None

    @classmethod
    def from_dict(cls, data: dict) -> "DomainResult":
        return cls(
            domain=data["domain"],
            available=data.get("available"),
            confidence=data.get("confidence", "low"),
            tld=data.get("tld", ""),
            source=data.get("source", ""),
            checked_at=data.get("checked_at", ""),
            cache_age_seconds=data.get("cache_age_seconds", 0),
            registration=Registration.from_dict(data.get("registration")),
            error=data.get("error"),
        )


@dataclass
class BulkCheckResponse:
    """Full response from a bulk domain check.

    Attributes:
        results: List of DomainResult objects.
        job_id: Present when verbose=True.
        queued_at: Present when verbose=True.
        completed_at: Present when verbose=True.
    """

    results: List[DomainResult]
    job_id: Optional[str] = None
    queued_at: Optional[str] = None
    completed_at: Optional[str] = None

    @classmethod
    def from_dict(cls, data: dict) -> "BulkCheckResponse":
        return cls(
            results=[DomainResult.from_dict(r) for r in data.get("results", [])],
            job_id=data.get("job_id"),
            queued_at=data.get("queued_at"),
            completed_at=data.get("completed_at"),
        )


@dataclass
class UsageInfo:
    """Account usage information.

    Attributes:
        plan: Current plan name.
        lookups_today: Lookups used today.
        lookups_limit: Monthly lookup limit.
        period: Billing period type.
    """

    plan: str
    lookups_today: int
    lookups_limit: int
    period: str

    @classmethod
    def from_dict(cls, data: dict) -> "UsageInfo":
        return cls(
            plan=data.get("plan", ""),
            lookups_today=data.get("lookups_today", 0),
            lookups_limit=data.get("lookups_limit", 0),
            period=data.get("period", ""),
        )

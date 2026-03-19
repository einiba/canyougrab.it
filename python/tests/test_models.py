"""Tests for canyougrabit response models."""

from canyougrabit.models import DomainResult, Registration, BulkCheckResponse, UsageInfo


class TestRegistration:
    def test_from_dict(self):
        data = {
            "registrar": "MarkMonitor Inc.",
            "created_at": "1997-09-15T04:00:00+00:00",
            "expires_at": "2028-09-14T04:00:00+00:00",
            "updated_at": "2024-08-02T00:00:00+00:00",
        }
        reg = Registration.from_dict(data)
        assert reg.registrar == "MarkMonitor Inc."
        assert reg.expires_at == "2028-09-14T04:00:00+00:00"

    def test_from_dict_none(self):
        assert Registration.from_dict(None) is None

    def test_from_dict_partial(self):
        reg = Registration.from_dict({"registrar": "Test"})
        assert reg.registrar == "Test"
        assert reg.created_at is None


class TestDomainResult:
    def test_available_domain(self):
        data = {
            "domain": "cool-startup.io",
            "available": True,
            "confidence": "high",
            "tld": "io",
            "source": "whois",
            "checked_at": "2026-03-17T15:01:12+00:00",
            "cache_age_seconds": 0,
            "registration": None,
        }
        result = DomainResult.from_dict(data)
        assert result.domain == "cool-startup.io"
        assert result.available is True
        assert result.confidence == "high"
        assert result.registration is None
        assert result.error is None

    def test_taken_domain(self):
        data = {
            "domain": "google.com",
            "available": False,
            "confidence": "high",
            "tld": "com",
            "source": "cache",
            "checked_at": "2026-03-17T14:24:59+00:00",
            "cache_age_seconds": 3821,
            "registration": {
                "registrar": "MarkMonitor Inc.",
                "created_at": "1997-09-15T04:00:00+00:00",
                "expires_at": "2028-09-14T04:00:00+00:00",
                "updated_at": "2024-08-02T00:00:00+00:00",
            },
        }
        result = DomainResult.from_dict(data)
        assert result.available is False
        assert result.registration is not None
        assert result.registration.registrar == "MarkMonitor Inc."

    def test_indeterminate_domain(self):
        data = {
            "domain": "example.museum",
            "available": None,
            "confidence": "low",
            "tld": "museum",
            "source": "dns",
            "checked_at": "2026-03-17T15:01:12+00:00",
            "cache_age_seconds": 0,
            "registration": None,
            "error": "dns_servfail",
        }
        result = DomainResult.from_dict(data)
        assert result.available is None
        assert result.confidence == "low"
        assert result.error == "dns_servfail"


class TestBulkCheckResponse:
    def test_basic(self):
        data = {
            "results": [
                {
                    "domain": "test.com",
                    "available": True,
                    "confidence": "high",
                    "tld": "com",
                    "source": "whois",
                    "checked_at": "2026-01-01T00:00:00+00:00",
                    "cache_age_seconds": 0,
                }
            ]
        }
        response = BulkCheckResponse.from_dict(data)
        assert len(response.results) == 1
        assert response.job_id is None

    def test_verbose(self):
        data = {
            "results": [],
            "job_id": "abc-123",
            "queued_at": "2026-01-01T00:00:00Z",
            "completed_at": "2026-01-01T00:00:01Z",
        }
        response = BulkCheckResponse.from_dict(data)
        assert response.job_id == "abc-123"
        assert response.completed_at is not None


class TestUsageInfo:
    def test_from_dict(self):
        data = {
            "plan": "pro",
            "lookups_today": 150,
            "lookups_limit": 50000,
            "period": "monthly",
        }
        info = UsageInfo.from_dict(data)
        assert info.plan == "pro"
        assert info.lookups_today == 150
        assert info.lookups_limit == 50000

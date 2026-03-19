"""Tests for the canyougrabit client."""

import json
from unittest.mock import patch, MagicMock

import pytest

from canyougrabit import CanYouGrabIt
from canyougrabit.exceptions import (
    AuthenticationError,
    RateLimitError,
    QuotaExceededError,
    ValidationError,
    TimeoutError,
    ServiceUnavailableError,
)


SAMPLE_RESPONSE = {
    "results": [
        {
            "domain": "example.com",
            "available": False,
            "confidence": "high",
            "tld": "com",
            "source": "cache",
            "checked_at": "2026-03-17T14:24:59+00:00",
            "cache_age_seconds": 3821,
            "registration": {
                "registrar": "IANA",
                "created_at": "1995-08-14T04:00:00+00:00",
                "expires_at": "2025-08-13T04:00:00+00:00",
                "updated_at": "2024-08-14T00:00:00+00:00",
            },
        },
        {
            "domain": "my-cool-startup.io",
            "available": True,
            "confidence": "high",
            "tld": "io",
            "source": "whois",
            "checked_at": "2026-03-17T15:01:12+00:00",
            "cache_age_seconds": 0,
            "registration": None,
        },
    ]
}


def _mock_response(status_code=200, json_data=None):
    mock = MagicMock()
    mock.status_code = status_code
    mock.json.return_value = json_data or {}
    mock.text = json.dumps(json_data or {})
    return mock


class TestCanYouGrabItClient:
    def setup_method(self):
        self.client = CanYouGrabIt("cyg_test_key_123")

    def test_init_sets_headers(self):
        assert self.client.session.headers["Authorization"] == "Bearer cyg_test_key_123"
        assert self.client.session.headers["Content-Type"] == "application/json"

    def test_init_custom_base_url(self):
        client = CanYouGrabIt("cyg_test", base_url="https://custom.api.com/")
        assert client.base_url == "https://custom.api.com"

    @patch("canyougrabit.client.requests.Session.post")
    def test_check_bulk_success(self, mock_post):
        mock_post.return_value = _mock_response(200, SAMPLE_RESPONSE)

        response = self.client.check_bulk(["example.com", "my-cool-startup.io"])

        assert len(response.results) == 2
        assert response.results[0].domain == "example.com"
        assert response.results[0].available is False
        assert response.results[0].registration.registrar == "IANA"
        assert response.results[1].domain == "my-cool-startup.io"
        assert response.results[1].available is True
        assert response.results[1].registration is None

    @patch("canyougrabit.client.requests.Session.post")
    def test_check_single(self, mock_post):
        mock_post.return_value = _mock_response(
            200,
            {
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
            },
        )

        result = self.client.check("test.com")
        assert result.domain == "test.com"
        assert result.available is True

    @patch("canyougrabit.client.requests.Session.post")
    def test_is_available(self, mock_post):
        mock_post.return_value = _mock_response(
            200,
            {
                "results": [
                    {
                        "domain": "free.io",
                        "available": True,
                        "confidence": "high",
                        "tld": "io",
                        "source": "whois",
                        "checked_at": "2026-01-01T00:00:00+00:00",
                        "cache_age_seconds": 0,
                    }
                ]
            },
        )

        assert self.client.is_available("free.io") is True

    def test_check_bulk_over_100(self):
        with pytest.raises(ValueError, match="Maximum 100"):
            self.client.check_bulk(["d.com"] * 101)

    @patch("canyougrabit.client.requests.Session.post")
    def test_auth_error(self, mock_post):
        mock_post.return_value = _mock_response(
            401, {"detail": "Invalid or revoked API key"}
        )

        with pytest.raises(AuthenticationError):
            self.client.check_bulk(["example.com"])

    @patch("canyougrabit.client.requests.Session.post")
    def test_rate_limit_error(self, mock_post):
        mock_post.return_value = _mock_response(
            429,
            {
                "error": "Per-minute rate limit exceeded",
                "message": "You have made 31 requests this minute.",
                "retry_after_seconds": 15,
            },
        )

        with pytest.raises(RateLimitError) as exc_info:
            self.client.check_bulk(["example.com"])

        assert exc_info.value.retry_after_seconds == 15

    @patch("canyougrabit.client.requests.Session.post")
    def test_quota_exceeded_error(self, mock_post):
        mock_post.return_value = _mock_response(
            429,
            {
                "error": "Monthly quota exceeded",
                "message": "You have used 500 of your 500 monthly domain lookups.",
                "usage": {"monthly_lookups": 500, "monthly_limit": 500},
            },
        )

        with pytest.raises(QuotaExceededError) as exc_info:
            self.client.check_bulk(["example.com"])

        assert exc_info.value.monthly_lookups == 500
        assert exc_info.value.monthly_limit == 500

    @patch("canyougrabit.client.requests.Session.post")
    def test_validation_error(self, mock_post):
        mock_post.return_value = _mock_response(
            400, {"error": "Provide a domains array"}
        )

        with pytest.raises(ValidationError):
            self.client.check_bulk(["example.com"])

    @patch("canyougrabit.client.requests.Session.post")
    def test_timeout_error(self, mock_post):
        mock_post.return_value = _mock_response(
            504,
            {
                "error": "Processing timeout",
                "message": "Results were not ready within 45 seconds.",
            },
        )

        with pytest.raises(TimeoutError):
            self.client.check_bulk(["example.com"])

    @patch("canyougrabit.client.requests.Session.post")
    def test_service_unavailable(self, mock_post):
        mock_post.return_value = _mock_response(
            503, {"error": "Service temporarily unavailable"}
        )

        with pytest.raises(ServiceUnavailableError):
            self.client.check_bulk(["example.com"])

    @patch("canyougrabit.client.requests.Session.post")
    def test_verbose_mode(self, mock_post):
        mock_post.return_value = _mock_response(
            200,
            {
                "results": [],
                "job_id": "abc-123",
                "queued_at": "2026-01-01T00:00:00Z",
                "completed_at": "2026-01-01T00:00:01Z",
            },
        )

        response = self.client.check_bulk([], verbose=True)
        assert response.job_id == "abc-123"
        assert response.queued_at is not None


class TestUsage:
    def setup_method(self):
        self.client = CanYouGrabIt("cyg_test_key_123")

    @patch("canyougrabit.client.requests.Session.get")
    def test_usage(self, mock_get):
        mock_get.return_value = _mock_response(
            200,
            {
                "plan": "free",
                "lookups_today": 42,
                "lookups_limit": 500,
                "period": "monthly",
            },
        )

        info = self.client.usage()
        assert info.plan == "free"
        assert info.lookups_today == 42
        assert info.lookups_limit == 500

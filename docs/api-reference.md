# canyougrab.it API Reference

Complete API reference for the [canyougrab.it](https://canyougrab.it) bulk domain availability API.

## Base URL

```
https://api.canyougrab.it
```

## Authentication

All API requests require a Bearer token in the `Authorization` header:

```
Authorization: Bearer cyg_your_api_key
```

API keys are prefixed with `cyg_`. Get your free key at [canyougrab.it](https://canyougrab.it).

## Endpoints

### POST /api/check/bulk

Check availability of up to 100 domains in a single request. The connection is held open (up to 45 seconds) until all results are ready.

**Query Parameters:**

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `verbose` | boolean | `false` | Include `job_id`, `queued_at`, `completed_at` in response |

**Request Body:**

```json
{
  "domains": ["google.com", "my-cool-startup.io", "example.museum"]
}
```

- `domains` (array of strings, required): Max 100 items (30 on the Free plan, 100 on all paid plans).

**Response (200 OK):**

```json
{
  "results": [
    {
      "domain": "google.com",
      "available": false,
      "confidence": "high",
      "tld": "com",
      "source": "cache",
      "checked_at": "2026-03-17T14:24:59+00:00",
      "cache_age_seconds": 3821,
      "registration": {
        "registrar": "MarkMonitor Inc.",
        "created_at": "1997-09-15T04:00:00+00:00",
        "expires_at": "2028-09-14T04:00:00+00:00",
        "updated_at": "2024-08-02T00:00:00+00:00"
      }
    },
    {
      "domain": "my-cool-startup.io",
      "available": true,
      "confidence": "high",
      "tld": "io",
      "source": "whois",
      "checked_at": "2026-03-17T15:01:12+00:00",
      "cache_age_seconds": 0,
      "registration": null
    },
    {
      "domain": "example.museum",
      "available": null,
      "confidence": "low",
      "tld": "museum",
      "source": "dns",
      "checked_at": "2026-03-17T15:01:12+00:00",
      "cache_age_seconds": 0,
      "registration": null,
      "error": "dns_servfail"
    }
  ]
}
```

With `verbose=true`, the response also includes `job_id`, `queued_at`, and `completed_at` at the top level.

### Response Fields

| Field | Type | Description |
|-------|------|-------------|
| `domain` | string | The domain that was checked |
| `available` | boolean or null | `true` = registrable, `false` = registered, `null` = could not determine |
| `confidence` | string | `"high"` = verified by DNS+WHOIS. `"medium"` = DNS only. `"low"` = DNS failure or stale cache |
| `tld` | string | Extracted top-level domain |
| `source` | string | `"dns"`, `"whois"`, or `"cache"` — how the result was determined |
| `checked_at` | string | ISO 8601 timestamp |
| `cache_age_seconds` | integer | 0 = fresh lookup |
| `registration` | object or null | Present for taken domains when WHOIS data is available |
| `registration.registrar` | string or null | Registrar name |
| `registration.created_at` | string or null | Domain creation date (ISO 8601) |
| `registration.expires_at` | string or null | Domain expiration date (ISO 8601) |
| `registration.updated_at` | string or null | Last WHOIS record update (ISO 8601) |
| `error` | string | Present only when `available` is null (e.g. `"dns_servfail"`, `"dns_timeout"`) |

### GET /api/account/usage

Get current account usage.

**Response:**

```json
{
  "plan": "free",
  "lookups_today": 42,
  "lookups_limit": 500,
  "period": "monthly"
}
```

### GET /api/account/quota-check

Lightweight quota check.

**Response:**

```json
{
  "consumer": "key-id",
  "monthly_lookups": 42,
  "minute_lookups": 3
}
```

## Error Responses

| Status | Error | Description |
|--------|-------|-------------|
| 400 | `Provide a domains array` | Request body missing or malformed |
| 400 | `Maximum 30 domains per request on your free plan` | Free plan domain cap exceeded |
| 401 | `Missing or invalid Authorization header` | No API key provided |
| 401 | `Invalid or revoked API key` | API key is invalid |
| 422 | Validation error | Request body validation failed |
| 429 | `Per-minute rate limit exceeded` | Too many requests per minute |
| 429 | `Monthly quota exceeded` | Monthly lookup limit reached |
| 429 | `IP per-minute rate limit exceeded` | IP-level anti-abuse limit |
| 429 | `IP daily rate limit exceeded` | IP-level daily anti-abuse limit |
| 500 | `Job processing failed` | Internal error |
| 503 | `Service temporarily unavailable` | API is down |
| 504 | `Processing timeout` | Results not ready within 45 seconds |

### Rate Limit Response (429)

Per-minute rate limit:

```json
{
  "error": "Per-minute rate limit exceeded",
  "message": "You have made X requests this minute. Your plan allows Y per minute.",
  "retry_after_seconds": 15
}
```

Monthly quota exceeded:

```json
{
  "error": "Monthly quota exceeded",
  "message": "You have used X of your Y monthly domain lookups.",
  "usage": {
    "monthly_lookups": 500,
    "monthly_limit": 500
  }
}
```

## Plans

| Plan | Price | Monthly Lookups | Per-Minute Limit | Max Domains/Request |
|------|-------|----------------|-----------------|---------------------|
| Free | $0 | 500 | 30 | 30 |
| Verified | $0 | 10,000 | 100 | 100 |
| Basic | $5/mo | 20,000 | 300 | 100 |
| Pro | $7/mo | 50,000 | 1,000 | 100 |
| Business | $9/mo | 300,000 | 3,000 | 100 |

Sign up at [canyougrab.it](https://canyougrab.it) — free tier requires no credit card.

## Lookup Pipeline

Domain checks flow through three stages for maximum accuracy:

1. **Cache** (Valkey) — instant, returns `source: "cache"`
2. **DNS** (NS query via Unbound) — <100ms, returns `source: "dns"`
3. **WHOIS/RDAP** — 200-1000ms, runs when DNS indicates the domain may be available, returns `source: "whois"`

The `confidence` field reflects how far through the pipeline the check progressed. `"high"` means DNS+WHOIS verification; `"medium"` means DNS-only; `"low"` means a DNS failure occurred or the cache is stale.

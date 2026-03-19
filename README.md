# canyougrabit — Bulk Domain Availability Check for Python & Node.js

[![PyPI version](https://badge.fury.io/py/canyougrabit.svg)](https://pypi.org/project/canyougrabit/)
[![npm version](https://badge.fury.io/js/canyougrabit.svg)](https://www.npmjs.com/package/canyougrabit)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**Check up to 100 domains for availability in a single API call.** A Python and Node.js wrapper for the [canyougrab.it](https://canyougrab.it) bulk domain availability API.

## Why canyougrabit?

Checking domain availability one at a time is slow, and raw WHOIS lookups return inconsistent data across registrars and TLDs. canyougrabit lets you **check multiple domains at once** — up to 100 per request — and get back clean, structured JSON with real-time DNS + WHOIS results. It's a reliable WHOIS API alternative that works the same way across every TLD.

Whether you're building a domain checker tool, scanning for expiring domains, or brainstorming startup names, this library gives you a simple, programmatic domain check with consistent results.

## Features

- **Batch checking** — check up to 100 domains per API call
- **Python and Node.js** support with idiomatic clients
- **TypeScript types** included out of the box
- **Async/await** support (Node.js) and clean synchronous API (Python)
- **Structured responses** — availability, confidence level, WHOIS registration data, cache status
- **Smart error handling** — typed exceptions for rate limits, quota, auth, and timeouts
- **Free tier available** — 500 lookups/month, no credit card required

## Quick Start (Python)

```bash
pip install canyougrabit
```

```python
from canyougrabit import CanYouGrabIt

client = CanYouGrabIt("cyg_your_api_key")

# Check if a domain is available
result = client.check("my-cool-startup.io")
print(f"{result.domain}: {'available' if result.available else 'taken'}")
# my-cool-startup.io: available

# Bulk domain availability check — up to 100 domains at once
response = client.check_bulk([
    "acmecorp.com",
    "acmecorp.io",
    "acmecorp.dev",
    "getacme.com",
    "tryacme.io",
])

for r in response.results:
    status = "available" if r.available else "taken" if r.available is False else "unknown"
    print(f"{r.domain}: {status} (confidence: {r.confidence}, source: {r.source})")
```

Response fields include `available` (bool or None), `confidence` ("high"/"medium"/"low"), `tld`, `source` ("dns"/"whois"/"cache"), `checked_at`, `cache_age_seconds`, and `registration` details (registrar, creation/expiry dates) for taken domains.

## Quick Start (Node.js / TypeScript)

```bash
npm install canyougrabit
```

```typescript
import { CanYouGrabIt } from "canyougrabit";
import type { DomainResult } from "canyougrabit";

const client = new CanYouGrabIt("cyg_your_api_key");

// Check a single domain
const result: DomainResult = await client.check("my-cool-startup.io");
console.log(`${result.domain}: ${result.available ? "available" : "taken"}`);

// Bulk check — up to 100 domains in one API call
const { results } = await client.checkBulk([
  "acmecorp.com",
  "acmecorp.io",
  "acmecorp.dev",
  "getacme.com",
  "tryacme.io",
]);

for (const r of results) {
  const status = r.available ? "available" : r.available === false ? "taken" : "unknown";
  console.log(`${r.domain}: ${status} (confidence: ${r.confidence})`);
}
```

Zero runtime dependencies — uses the built-in `fetch` API (Node.js 18+).

## Examples

Complete, runnable example scripts are included for both Python and Node.js:

| Example | Description |
|---------|-------------|
| [basic_check.py](python/examples/basic_check.py) / [basic-check.ts](node/examples/basic-check.ts) | Check a single domain and display results |
| [bulk_check.py](python/examples/bulk_check.py) / [bulk-check.ts](node/examples/bulk-check.ts) | Check 20 domains at once with formatted output |
| [domain_generator.py](python/examples/domain_generator.py) / [domain-generator.ts](node/examples/domain-generator.ts) | Generate domain name ideas from a keyword and check availability |
| [csv_checker.py](python/examples/csv_checker.py) / [csv-checker.ts](node/examples/csv-checker.ts) | Read domains from a CSV, check in batches, export results |

## API Reference

### Client

**Python:**

```python
from canyougrabit import CanYouGrabIt

client = CanYouGrabIt(api_key, base_url=None, timeout=60)
```

**Node.js:**

```typescript
import { CanYouGrabIt } from "canyougrabit";

const client = new CanYouGrabIt(apiKey, { baseUrl?, timeout? });
```

### Methods

| Method | Returns | Description |
|--------|---------|-------------|
| `check_bulk(domains)` / `checkBulk(domains)` | `BulkCheckResponse` | Check up to 100 domains in a single request. Accepts an optional `verbose` flag to include job metadata. |
| `check(domain)` | `DomainResult` | Check availability of a single domain. |
| `is_available(domain)` / `isAvailable(domain)` | `bool` / `boolean` | Returns `True`/`true` if the domain is available for registration. |
| `usage()` | `UsageInfo` | Get current account usage (plan, lookups used, limit). |

### DomainResult Fields

| Field | Type | Description |
|-------|------|-------------|
| `domain` | `string` | The domain that was checked |
| `available` | `bool \| None` / `boolean \| null` | `true` = registrable, `false` = registered, `null` = could not determine |
| `confidence` | `string` | `"high"`, `"medium"`, or `"low"` — indicates result reliability |
| `tld` | `string` | Extracted top-level domain |
| `source` | `string` | `"dns"`, `"whois"`, or `"cache"` — how the result was determined |
| `checked_at` | `string` | ISO 8601 timestamp of when the data was gathered |
| `cache_age_seconds` | `int` / `number` | `0` means a fresh lookup was performed |
| `registration` | `Registration \| None` / `Registration \| null` | WHOIS details for taken domains (registrar, created_at, expires_at, updated_at) |
| `error` | `string \| None` / `string?` | Present when `available` is null (e.g. `"dns_servfail"`, `"dns_timeout"`) |

### Error Handling

Both clients raise typed exceptions you can catch:

```python
from canyougrabit import CanYouGrabIt, RateLimitError, QuotaExceededError

client = CanYouGrabIt("cyg_your_api_key")

try:
    response = client.check_bulk(domains)
except RateLimitError as e:
    print(f"Rate limited — retry in {e.retry_after_seconds}s")
except QuotaExceededError as e:
    print(f"Monthly quota reached: {e.monthly_lookups}/{e.monthly_limit}")
```

| Exception / Error | HTTP Status | When |
|-------------------|-------------|------|
| `AuthenticationError` | 401 | API key is missing, invalid, or revoked |
| `RateLimitError` | 429 | Per-minute rate limit exceeded |
| `QuotaExceededError` | 429 | Monthly lookup quota exceeded |
| `ValidationError` | 400 / 422 | Invalid request body |
| `TimeoutError` | 504 | Server processing exceeded 45 seconds |
| `ServiceUnavailableError` | 503 | API temporarily down |

## Comparison with Other Approaches

How does a bulk domain availability check through canyougrab.it compare to other methods of checking if a domain is available?

| Feature | canyougrab.it | python-whois | Raw WHOIS | Other Domain APIs |
|---------|--------------|--------------|-----------|-------------------|
| Batch support | Up to 100 per call | One at a time | One at a time | Varies (often 1) |
| Rate limits | Generous (plan-based) | None (but servers block you) | Aggressive throttling | Varies |
| Response format | Structured JSON | Parsed dict (inconsistent) | Raw text | Varies |
| Consistency across TLDs | High | Low | Low | Medium |
| Real-time data | Yes (DNS + WHOIS) | Yes (WHOIS only) | Yes | Varies |
| Free tier | 500 lookups/month | Unlimited (but unreliable) | Free (but painful) | Rarely free |
| Confidence scoring | Yes | No | No | Rarely |
| Registration details | Yes (registrar, dates) | Yes (when parseable) | Yes (raw) | Varies |

## Use Cases

- **Domain investors** scanning for expiring or newly available domains at scale
- **SaaS builders** checking if their product name is available across multiple TLDs
- **Registrar platforms** integrating a fast domain availability lookup into their search
- **Startup founders** brainstorming domain names and instantly checking availability
- **SEO tools** that need to check domain availability as part of a larger workflow
- **Brand protection teams** monitoring domain registrations across TLD variants

## Getting an API Key

Sign up at [canyougrab.it](https://canyougrab.it) to get your free API key — **500 lookups per month, no credit card required**.

Paid plans start at $5/month for 20,000 lookups, scaling up to 300,000 lookups/month on the Business plan. See [canyougrab.it](https://canyougrab.it) for current pricing.

## Contributing

Contributions are welcome! To get started:

1. Fork this repository
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Make your changes
4. Run the tests:
   - **Python:** `cd python && pip install -e ".[dev]" && pytest`
   - **Node.js:** `cd node && npm install && npm test`
5. Commit your changes and open a pull request

Please open an issue first if you'd like to discuss a larger change.

## License

[MIT](LICENSE) — use it however you want.

---

Built with the [canyougrab.it](https://canyougrab.it) domain availability API.

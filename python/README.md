# canyougrabit — Python Package

Python wrapper for the [canyougrab.it](https://canyougrab.it) bulk domain availability API.

For full documentation, see the [main README](../README.md).

## Installation

```bash
pip install canyougrabit
```

## Quick Start

```python
from canyougrabit import CanYouGrabIt

client = CanYouGrabIt("cyg_your_api_key")

# Check a single domain
result = client.check("example.com")
print(f"{result.domain}: {'available' if result.available else 'taken'}")

# Bulk check up to 100 domains
response = client.check_bulk(["startup.io", "mybrand.dev", "coolapp.com"])
for r in response.results:
    print(f"{r.domain}: available={r.available}, confidence={r.confidence}")
```

## Examples

See the [examples/](examples/) directory for complete, runnable scripts.

## Get an API Key

Sign up for free at [canyougrab.it](https://canyougrab.it) — 500 lookups/month, no credit card required.

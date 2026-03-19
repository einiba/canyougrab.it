#!/usr/bin/env python3
"""Check multiple domains for availability in a single API call.

Demonstrates the bulk domain availability check — up to 100 domains
per request with structured JSON results.

Usage:
    export CANYOUGRABIT_API_KEY="cyg_your_api_key"
    python bulk_check.py

Get your free API key at https://canyougrab.it
"""

import os
import sys

from canyougrabit import CanYouGrabIt, RateLimitError, QuotaExceededError

API_KEY = os.environ.get("CANYOUGRABIT_API_KEY", "")

DOMAINS = [
    "acmecorp.com",
    "acmecorp.io",
    "acmecorp.dev",
    "acmecorp.app",
    "getacme.com",
    "acmeapp.com",
    "tryacme.com",
    "acmehq.com",
    "acme.tools",
    "acme.so",
    "useacme.com",
    "acme.sh",
    "myacme.com",
    "goacme.io",
    "acme.run",
    "joinacme.com",
    "acmelabs.dev",
    "acme.studio",
    "buildacme.com",
    "acme.works",
]


def main():
    if not API_KEY:
        print("Set CANYOUGRABIT_API_KEY environment variable.")
        print("Get a free key at https://canyougrab.it")
        sys.exit(1)

    client = CanYouGrabIt(API_KEY)

    try:
        response = client.check_bulk(DOMAINS)
    except RateLimitError as e:
        print(f"Rate limited. Retry in {e.retry_after_seconds}s")
        sys.exit(1)
    except QuotaExceededError as e:
        print(f"Monthly quota exceeded: {e.monthly_lookups}/{e.monthly_limit}")
        sys.exit(1)

    available = []
    taken = []
    unknown = []

    for r in response.results:
        if r.available is True:
            available.append(r)
        elif r.available is False:
            taken.append(r)
        else:
            unknown.append(r)

    print(f"\nChecked {len(response.results)} domains\n")

    if available:
        print(f"AVAILABLE ({len(available)}):")
        for r in available:
            print(f"  {r.domain:<30} confidence={r.confidence}  source={r.source}")

    if taken:
        print(f"\nTAKEN ({len(taken)}):")
        for r in taken:
            registrar = r.registration.registrar if r.registration else "—"
            expires = r.registration.expires_at if r.registration else "—"
            print(f"  {r.domain:<30} registrar={registrar}  expires={expires}")

    if unknown:
        print(f"\nUNKNOWN ({len(unknown)}):")
        for r in unknown:
            print(f"  {r.domain:<30} error={r.error}")


if __name__ == "__main__":
    main()

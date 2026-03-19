#!/usr/bin/env python3
"""Generate domain name ideas from a keyword and check availability.

Takes a keyword and creates common variations (keyword.com, getkeyword.com,
keywordapp.io, etc.), then checks all of them in a single bulk API call.

Usage:
    export CANYOUGRABIT_API_KEY="cyg_your_api_key"
    python domain_generator.py acme
    python domain_generator.py "cloud storage"

Get your free API key at https://canyougrab.it
"""

import os
import sys

from canyougrabit import CanYouGrabIt

API_KEY = os.environ.get("CANYOUGRABIT_API_KEY", "")

PREFIXES = ["get", "try", "use", "go", "my", "the", "hey", "join", "build"]
SUFFIXES = ["app", "hq", "labs", "io", "dev", "hub", "run", "now", "ai"]
TLDS = [".com", ".io", ".dev", ".app", ".co", ".so", ".sh", ".tools", ".run"]


def generate_domains(keyword: str) -> list:
    """Generate domain variations from a keyword."""
    slug = keyword.lower().replace(" ", "")
    domains = set()

    # keyword + TLDs
    for tld in TLDS:
        domains.add(f"{slug}{tld}")

    # prefix + keyword
    for prefix in PREFIXES:
        domains.add(f"{prefix}{slug}.com")
        domains.add(f"{prefix}{slug}.io")

    # keyword + suffix
    for suffix in SUFFIXES:
        domains.add(f"{slug}{suffix}.com")

    return sorted(domains)[:100]  # Cap at 100 for a single API call


def main():
    if not API_KEY:
        print("Set CANYOUGRABIT_API_KEY environment variable.")
        print("Get a free key at https://canyougrab.it")
        sys.exit(1)

    keyword = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "acme"
    domains = generate_domains(keyword)

    print(f'Generated {len(domains)} domain ideas for "{keyword}"\n')

    client = CanYouGrabIt(API_KEY)
    response = client.check_bulk(domains)

    available = [r for r in response.results if r.available is True]
    available.sort(key=lambda r: r.domain)

    if available:
        print(f"AVAILABLE ({len(available)} of {len(response.results)}):\n")
        for r in available:
            print(f"  {r.domain}")
    else:
        print("No available domains found. Try a different keyword.")


if __name__ == "__main__":
    main()

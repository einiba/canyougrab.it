#!/usr/bin/env python3
"""Check a single domain for availability using canyougrab.it.

Usage:
    export CANYOUGRABIT_API_KEY="cyg_your_api_key"
    python basic_check.py example.com

Get your free API key at https://canyougrab.it
"""

import os
import sys

from canyougrabit import CanYouGrabIt, AuthenticationError

API_KEY = os.environ.get("CANYOUGRABIT_API_KEY", "")


def main():
    if not API_KEY:
        print("Set CANYOUGRABIT_API_KEY environment variable.")
        print("Get a free key at https://canyougrab.it")
        sys.exit(1)

    domain = sys.argv[1] if len(sys.argv) > 1 else "example.com"

    client = CanYouGrabIt(API_KEY)

    try:
        result = client.check(domain)
    except AuthenticationError:
        print("Invalid API key. Check your key at https://canyougrab.it")
        sys.exit(1)

    print(f"Domain:     {result.domain}")
    print(f"Available:  {result.available}")
    print(f"Confidence: {result.confidence}")
    print(f"Source:     {result.source}")
    print(f"TLD:        {result.tld}")

    if result.registration:
        print(f"Registrar:  {result.registration.registrar}")
        print(f"Expires:    {result.registration.expires_at}")

    if result.error:
        print(f"Error:      {result.error}")


if __name__ == "__main__":
    main()

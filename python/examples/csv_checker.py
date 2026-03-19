#!/usr/bin/env python3
"""Check domains from a CSV file and write results to a new CSV.

Reads a CSV file with a 'domain' column, checks availability in batches
of 100, and outputs a results CSV with availability, confidence, and
registration details.

Usage:
    export CANYOUGRABIT_API_KEY="cyg_your_api_key"
    python csv_checker.py domains.csv results.csv

Input CSV format (one column named 'domain'):
    domain
    example.com
    my-startup.io
    coolbrand.dev

Get your free API key at https://canyougrab.it
"""

import csv
import os
import sys
import time

from canyougrabit import CanYouGrabIt, RateLimitError

API_KEY = os.environ.get("CANYOUGRABIT_API_KEY", "")
BATCH_SIZE = 100


def read_domains(input_path: str) -> list:
    """Read domain names from a CSV file."""
    domains = []
    with open(input_path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            domain = row.get("domain", "").strip()
            if domain:
                domains.append(domain)
    return domains


def main():
    if not API_KEY:
        print("Set CANYOUGRABIT_API_KEY environment variable.")
        print("Get a free key at https://canyougrab.it")
        sys.exit(1)

    if len(sys.argv) < 3:
        print("Usage: python csv_checker.py <input.csv> <output.csv>")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2]

    domains = read_domains(input_path)
    print(f"Loaded {len(domains)} domains from {input_path}")

    client = CanYouGrabIt(API_KEY)
    all_results = []

    # Process in batches of 100
    for i in range(0, len(domains), BATCH_SIZE):
        batch = domains[i : i + BATCH_SIZE]
        batch_num = (i // BATCH_SIZE) + 1
        total_batches = (len(domains) + BATCH_SIZE - 1) // BATCH_SIZE

        print(f"Checking batch {batch_num}/{total_batches} ({len(batch)} domains)...")

        try:
            response = client.check_bulk(batch)
            all_results.extend(response.results)
        except RateLimitError as e:
            wait = e.retry_after_seconds or 10
            print(f"Rate limited. Waiting {wait}s...")
            time.sleep(wait)
            response = client.check_bulk(batch)
            all_results.extend(response.results)

    # Write results CSV
    with open(output_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "domain",
                "available",
                "confidence",
                "source",
                "tld",
                "registrar",
                "expires_at",
                "error",
            ]
        )
        for r in all_results:
            writer.writerow(
                [
                    r.domain,
                    r.available,
                    r.confidence,
                    r.source,
                    r.tld,
                    r.registration.registrar if r.registration else "",
                    r.registration.expires_at if r.registration else "",
                    r.error or "",
                ]
            )

    available_count = sum(1 for r in all_results if r.available is True)
    print(f"\nDone! {available_count}/{len(all_results)} domains available.")
    print(f"Results written to {output_path}")


if __name__ == "__main__":
    main()

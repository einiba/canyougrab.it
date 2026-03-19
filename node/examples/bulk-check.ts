/**
 * Check multiple domains for availability in a single API call.
 *
 * Demonstrates the bulk domain availability check — up to 100 domains
 * per request with structured JSON results.
 *
 * Usage:
 *   export CANYOUGRABIT_API_KEY="cyg_your_api_key"
 *   npx ts-node examples/bulk-check.ts
 *
 * Get your free API key at https://canyougrab.it
 */

import { CanYouGrabIt, RateLimitError, QuotaExceededError } from "../src";

const API_KEY = process.env.CANYOUGRABIT_API_KEY ?? "";

const DOMAINS = [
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
];

async function main() {
  if (!API_KEY) {
    console.error("Set CANYOUGRABIT_API_KEY environment variable.");
    console.error("Get a free key at https://canyougrab.it");
    process.exit(1);
  }

  const client = new CanYouGrabIt(API_KEY);

  try {
    const { results } = await client.checkBulk(DOMAINS);

    const available = results.filter((r) => r.available === true);
    const taken = results.filter((r) => r.available === false);
    const unknown = results.filter((r) => r.available === null);

    console.log(`\nChecked ${results.length} domains\n`);

    if (available.length) {
      console.log(`AVAILABLE (${available.length}):`);
      for (const r of available) {
        console.log(`  ${r.domain.padEnd(30)} confidence=${r.confidence}  source=${r.source}`);
      }
    }

    if (taken.length) {
      console.log(`\nTAKEN (${taken.length}):`);
      for (const r of taken) {
        const registrar = r.registration?.registrar ?? "—";
        const expires = r.registration?.expires_at ?? "—";
        console.log(`  ${r.domain.padEnd(30)} registrar=${registrar}  expires=${expires}`);
      }
    }

    if (unknown.length) {
      console.log(`\nUNKNOWN (${unknown.length}):`);
      for (const r of unknown) {
        console.log(`  ${r.domain.padEnd(30)} error=${r.error}`);
      }
    }
  } catch (err) {
    if (err instanceof RateLimitError) {
      console.error(`Rate limited. Retry in ${err.retryAfterSeconds}s`);
    } else if (err instanceof QuotaExceededError) {
      console.error(
        `Monthly quota exceeded: ${err.monthlyLookups}/${err.monthlyLimit}`
      );
    } else {
      throw err;
    }
  }
}

main();

/**
 * Check a single domain for availability using canyougrab.it.
 *
 * Usage:
 *   export CANYOUGRABIT_API_KEY="cyg_your_api_key"
 *   npx ts-node examples/basic-check.ts example.com
 *
 * Get your free API key at https://canyougrab.it
 */

import { CanYouGrabIt, AuthenticationError } from "../src";

const API_KEY = process.env.CANYOUGRABIT_API_KEY ?? "";

async function main() {
  if (!API_KEY) {
    console.error("Set CANYOUGRABIT_API_KEY environment variable.");
    console.error("Get a free key at https://canyougrab.it");
    process.exit(1);
  }

  const domain = process.argv[2] ?? "example.com";
  const client = new CanYouGrabIt(API_KEY);

  try {
    const result = await client.check(domain);

    console.log(`Domain:     ${result.domain}`);
    console.log(`Available:  ${result.available}`);
    console.log(`Confidence: ${result.confidence}`);
    console.log(`Source:     ${result.source}`);
    console.log(`TLD:        ${result.tld}`);

    if (result.registration) {
      console.log(`Registrar:  ${result.registration.registrar}`);
      console.log(`Expires:    ${result.registration.expires_at}`);
    }

    if (result.error) {
      console.log(`Error:      ${result.error}`);
    }
  } catch (err) {
    if (err instanceof AuthenticationError) {
      console.error("Invalid API key. Check your key at https://canyougrab.it");
      process.exit(1);
    }
    throw err;
  }
}

main();

/**
 * Check domains from a CSV file and write results to a new CSV.
 *
 * Reads a CSV file with a 'domain' column, checks availability in batches
 * of 100, and outputs a results CSV with availability, confidence, and
 * registration details.
 *
 * Usage:
 *   export CANYOUGRABIT_API_KEY="cyg_your_api_key"
 *   npx ts-node examples/csv-checker.ts domains.csv results.csv
 *
 * Input CSV format:
 *   domain
 *   example.com
 *   my-startup.io
 *   coolbrand.dev
 *
 * Get your free API key at https://canyougrab.it
 */

import { readFileSync, writeFileSync } from "fs";
import { CanYouGrabIt, RateLimitError, DomainResult } from "../src";

const API_KEY = process.env.CANYOUGRABIT_API_KEY ?? "";
const BATCH_SIZE = 100;

function readDomains(inputPath: string): string[] {
  const content = readFileSync(inputPath, "utf-8");
  const lines = content.trim().split("\n");
  // Skip header row
  return lines
    .slice(1)
    .map((line) => line.trim().split(",")[0].trim())
    .filter(Boolean);
}

function resultToCsvRow(r: DomainResult): string {
  return [
    r.domain,
    String(r.available),
    r.confidence,
    r.source,
    r.tld,
    r.registration?.registrar ?? "",
    r.registration?.expires_at ?? "",
    r.error ?? "",
  ]
    .map((field) => `"${field}"`)
    .join(",");
}

function sleep(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function main() {
  if (!API_KEY) {
    console.error("Set CANYOUGRABIT_API_KEY environment variable.");
    console.error("Get a free key at https://canyougrab.it");
    process.exit(1);
  }

  if (process.argv.length < 4) {
    console.error("Usage: npx ts-node csv-checker.ts <input.csv> <output.csv>");
    process.exit(1);
  }

  const inputPath = process.argv[2];
  const outputPath = process.argv[3];

  const domains = readDomains(inputPath);
  console.log(`Loaded ${domains.length} domains from ${inputPath}`);

  const client = new CanYouGrabIt(API_KEY);
  const allResults: DomainResult[] = [];

  for (let i = 0; i < domains.length; i += BATCH_SIZE) {
    const batch = domains.slice(i, i + BATCH_SIZE);
    const batchNum = Math.floor(i / BATCH_SIZE) + 1;
    const totalBatches = Math.ceil(domains.length / BATCH_SIZE);

    console.log(
      `Checking batch ${batchNum}/${totalBatches} (${batch.length} domains)...`
    );

    try {
      const { results } = await client.checkBulk(batch);
      allResults.push(...results);
    } catch (err) {
      if (err instanceof RateLimitError) {
        const wait = err.retryAfterSeconds ?? 10;
        console.log(`Rate limited. Waiting ${wait}s...`);
        await sleep(wait * 1000);
        const { results } = await client.checkBulk(batch);
        allResults.push(...results);
      } else {
        throw err;
      }
    }
  }

  const header =
    '"domain","available","confidence","source","tld","registrar","expires_at","error"';
  const rows = allResults.map(resultToCsvRow);
  writeFileSync(outputPath, [header, ...rows].join("\n"), "utf-8");

  const availableCount = allResults.filter((r) => r.available === true).length;
  console.log(
    `\nDone! ${availableCount}/${allResults.length} domains available.`
  );
  console.log(`Results written to ${outputPath}`);
}

main();

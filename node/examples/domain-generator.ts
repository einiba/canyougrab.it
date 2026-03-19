/**
 * Generate domain name ideas from a keyword and check availability.
 *
 * Takes a keyword and creates common variations (keyword.com, getkeyword.com,
 * keywordapp.io, etc.), then checks all of them in a single bulk API call.
 *
 * Usage:
 *   export CANYOUGRABIT_API_KEY="cyg_your_api_key"
 *   npx ts-node examples/domain-generator.ts acme
 *
 * Get your free API key at https://canyougrab.it
 */

import { CanYouGrabIt } from "../src";

const API_KEY = process.env.CANYOUGRABIT_API_KEY ?? "";

const PREFIXES = ["get", "try", "use", "go", "my", "the", "hey", "join", "build"];
const SUFFIXES = ["app", "hq", "labs", "io", "dev", "hub", "run", "now", "ai"];
const TLDS = [".com", ".io", ".dev", ".app", ".co", ".so", ".sh", ".tools", ".run"];

function generateDomains(keyword: string): string[] {
  const slug = keyword.toLowerCase().replace(/\s+/g, "");
  const domains = new Set<string>();

  for (const tld of TLDS) {
    domains.add(`${slug}${tld}`);
  }

  for (const prefix of PREFIXES) {
    domains.add(`${prefix}${slug}.com`);
    domains.add(`${prefix}${slug}.io`);
  }

  for (const suffix of SUFFIXES) {
    domains.add(`${slug}${suffix}.com`);
  }

  return [...domains].sort().slice(0, 100);
}

async function main() {
  if (!API_KEY) {
    console.error("Set CANYOUGRABIT_API_KEY environment variable.");
    console.error("Get a free key at https://canyougrab.it");
    process.exit(1);
  }

  const keyword = process.argv.slice(2).join(" ") || "acme";
  const domains = generateDomains(keyword);

  console.log(`Generated ${domains.length} domain ideas for "${keyword}"\n`);

  const client = new CanYouGrabIt(API_KEY);
  const { results } = await client.checkBulk(domains);

  const available = results
    .filter((r) => r.available === true)
    .sort((a, b) => a.domain.localeCompare(b.domain));

  if (available.length) {
    console.log(`AVAILABLE (${available.length} of ${results.length}):\n`);
    for (const r of available) {
      console.log(`  ${r.domain}`);
    }
  } else {
    console.log("No available domains found. Try a different keyword.");
  }
}

main();

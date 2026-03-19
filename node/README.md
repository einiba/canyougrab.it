# canyougrabit — Node.js / TypeScript Package

Node.js/TypeScript wrapper for the [canyougrab.it](https://canyougrab.it) bulk domain availability API.

For full documentation, see the [main README](../README.md).

## Installation

```bash
npm install canyougrabit
```

## Quick Start

```typescript
import { CanYouGrabIt } from "canyougrabit";

const client = new CanYouGrabIt("cyg_your_api_key");

// Check a single domain
const result = await client.check("example.com");
console.log(`${result.domain}: ${result.available ? "available" : "taken"}`);

// Bulk check up to 100 domains
const { results } = await client.checkBulk([
  "startup.io",
  "mybrand.dev",
  "coolapp.com",
]);

for (const r of results) {
  console.log(`${r.domain}: available=${r.available}, confidence=${r.confidence}`);
}
```

## Features

- Zero runtime dependencies (uses built-in `fetch`)
- Full TypeScript types included
- Node.js 18+ required

## Examples

See the [examples/](examples/) directory for complete, runnable scripts.

## Get an API Key

Sign up for free at [canyougrab.it](https://canyougrab.it) — 500 lookups/month, no credit card required.

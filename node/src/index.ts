/**
 * canyougrabit — Node.js/TypeScript wrapper for the canyougrab.it bulk domain
 * availability API.
 *
 * Check up to 100 domains for availability in a single API call using
 * real-time DNS + WHOIS lookups.
 *
 * @example
 * ```typescript
 * import { CanYouGrabIt } from "canyougrabit";
 *
 * const client = new CanYouGrabIt("cyg_your_api_key");
 * const { results } = await client.checkBulk(["example.com", "my-startup.io"]);
 *
 * for (const r of results) {
 *   console.log(`${r.domain}: ${r.available ? "available" : "taken"}`);
 * }
 * ```
 *
 * Get your free API key at https://canyougrab.it
 *
 * @packageDocumentation
 */

export { CanYouGrabIt } from "./client";
export type {
  DomainResult,
  Registration,
  BulkCheckResponse,
  UsageInfo,
  CheckOptions,
  ClientOptions,
} from "./types";
export {
  CanYouGrabItError,
  AuthenticationError,
  RateLimitError,
  QuotaExceededError,
  ValidationError,
  TimeoutError,
  ServiceUnavailableError,
} from "./errors";

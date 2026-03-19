/**
 * TypeScript type definitions for the canyougrab.it API.
 *
 * @see https://canyougrab.it
 */

/** WHOIS registration details for a taken domain. */
export interface Registration {
  registrar: string | null;
  created_at: string | null;
  expires_at: string | null;
  updated_at: string | null;
}

/** Result of a domain availability check. */
export interface DomainResult {
  /** The domain that was checked. */
  domain: string;
  /** True if registrable, false if registered, null if indeterminate. */
  available: boolean | null;
  /** "high", "medium", or "low" — indicates result reliability. */
  confidence: "high" | "medium" | "low";
  /** The extracted top-level domain. */
  tld: string;
  /** How the result was obtained — "dns", "whois", or "cache". */
  source: "dns" | "whois" | "cache";
  /** ISO 8601 timestamp of when the data was gathered. */
  checked_at: string;
  /** 0 means a fresh lookup was performed. */
  cache_age_seconds: number;
  /** WHOIS registration details (present for taken domains). */
  registration: Registration | null;
  /** Present only when available is null (e.g. "dns_servfail"). */
  error?: string;
}

/** Full response from a bulk domain check. */
export interface BulkCheckResponse {
  results: DomainResult[];
  /** Present when verbose=true. */
  job_id?: string;
  /** Present when verbose=true. */
  queued_at?: string;
  /** Present when verbose=true. */
  completed_at?: string;
}

/** Account usage information. */
export interface UsageInfo {
  plan: string;
  lookups_today: number;
  lookups_limit: number;
  period: string;
}

/** Options for check methods. */
export interface CheckOptions {
  /** Include job_id, queued_at, completed_at in response. */
  verbose?: boolean;
}

/** Options for the CanYouGrabIt client constructor. */
export interface ClientOptions {
  /** API base URL. Override for testing only. */
  baseUrl?: string;
  /** Request timeout in milliseconds (default: 60000). */
  timeout?: number;
}

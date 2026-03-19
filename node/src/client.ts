/**
 * Main client for the canyougrab.it bulk domain availability API.
 *
 * Check up to 100 domains for availability in a single API call
 * using real-time DNS + WHOIS lookups.
 *
 * @example
 * ```typescript
 * import { CanYouGrabIt } from "canyougrabit";
 *
 * const client = new CanYouGrabIt("cyg_your_api_key");
 * const { results } = await client.checkBulk(["example.com", "startup.io"]);
 *
 * for (const r of results) {
 *   console.log(`${r.domain}: ${r.available ? "available" : "taken"}`);
 * }
 * ```
 *
 * Get your free API key at https://canyougrab.it
 */

import type {
  BulkCheckResponse,
  DomainResult,
  UsageInfo,
  CheckOptions,
  ClientOptions,
} from "./types";

import {
  CanYouGrabItError,
  AuthenticationError,
  RateLimitError,
  QuotaExceededError,
  ValidationError,
  TimeoutError,
  ServiceUnavailableError,
} from "./errors";

const DEFAULT_BASE_URL = "https://api.canyougrab.it";
const DEFAULT_TIMEOUT = 60_000;

export class CanYouGrabIt {
  private apiKey: string;
  private baseUrl: string;
  private timeout: number;

  /**
   * Create a new canyougrab.it API client.
   *
   * @param apiKey - Your API key (starts with `cyg_`). Get one free at https://canyougrab.it
   * @param options - Optional client configuration.
   */
  constructor(apiKey: string, options?: ClientOptions) {
    this.apiKey = apiKey;
    this.baseUrl = (options?.baseUrl ?? DEFAULT_BASE_URL).replace(/\/+$/, "");
    this.timeout = options?.timeout ?? DEFAULT_TIMEOUT;
  }

  /**
   * Check availability of up to 100 domains in a single request.
   *
   * @param domains - Array of domain names to check (max 100, or 30 on the free plan).
   * @param options - Optional check options.
   * @returns A BulkCheckResponse containing an array of DomainResult objects.
   *
   * @throws {AuthenticationError} If the API key is invalid or missing.
   * @throws {RateLimitError} If the per-minute rate limit is exceeded.
   * @throws {QuotaExceededError} If the monthly quota is exceeded.
   * @throws {ValidationError} If the request body is invalid.
   * @throws {TimeoutError} If processing exceeds the server timeout.
   * @throws {ServiceUnavailableError} If the API is temporarily down.
   */
  async checkBulk(
    domains: string[],
    options?: CheckOptions
  ): Promise<BulkCheckResponse> {
    if (domains.length > 100) {
      throw new Error("Maximum 100 domains per request");
    }

    const url = new URL(`${this.baseUrl}/api/check/bulk`);
    if (options?.verbose) {
      url.searchParams.set("verbose", "true");
    }

    const response = await this.request(url.toString(), {
      method: "POST",
      body: JSON.stringify({ domains }),
    });

    return response as BulkCheckResponse;
  }

  /**
   * Check availability of a single domain.
   *
   * @param domain - The domain name to check (e.g. "example.com").
   * @param options - Optional check options.
   * @returns A DomainResult for the domain.
   */
  async check(domain: string, options?: CheckOptions): Promise<DomainResult> {
    const response = await this.checkBulk([domain], options);
    return response.results[0];
  }

  /**
   * Check if a domain is available for registration.
   *
   * @param domain - The domain name to check.
   * @returns True if the domain is available, false otherwise.
   */
  async isAvailable(domain: string): Promise<boolean> {
    const result = await this.check(domain);
    return result.available === true;
  }

  /**
   * Get current account usage information.
   *
   * @returns A UsageInfo object with plan details and lookup counts.
   */
  async usage(): Promise<UsageInfo> {
    return this.request(`${this.baseUrl}/api/account/usage`, {
      method: "GET",
    }) as Promise<UsageInfo>;
  }

  private async request(url: string, init: RequestInit): Promise<unknown> {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), this.timeout);

    try {
      const response = await fetch(url, {
        ...init,
        headers: {
          Authorization: `Bearer ${this.apiKey}`,
          "Content-Type": "application/json",
          ...((init.headers as Record<string, string>) ?? {}),
        },
        signal: controller.signal,
      });

      if (!response.ok) {
        await this.handleError(response);
      }

      return response.json();
    } catch (err) {
      if (err instanceof CanYouGrabItError) throw err;
      if ((err as Error).name === "AbortError") {
        throw new TimeoutError("Request timed out");
      }
      throw new CanYouGrabItError((err as Error).message);
    } finally {
      clearTimeout(timer);
    }
  }

  private async handleError(response: Response): Promise<never> {
    const status = response.status;
    let body: Record<string, unknown>;

    try {
      body = (await response.json()) as Record<string, unknown>;
    } catch {
      throw new CanYouGrabItError(
        `API returned ${status}: ${await response.text()}`,
        status
      );
    }

    const errorMsg = String(
      body.error ?? body.detail ?? body.message ?? "Unknown error"
    );

    if (status === 401) {
      throw new AuthenticationError(errorMsg);
    }

    if (status === 429) {
      const msg = String(body.message ?? errorMsg);
      if (
        msg.toLowerCase().includes("quota") ||
        msg.toLowerCase().includes("monthly")
      ) {
        const usage = (body.usage as Record<string, number>) ?? {};
        throw new QuotaExceededError(
          msg,
          usage.monthly_lookups,
          usage.monthly_limit
        );
      }
      throw new RateLimitError(
        msg,
        body.retry_after_seconds as number | undefined
      );
    }

    if (status === 400 || status === 422) {
      throw new ValidationError(errorMsg, status);
    }

    if (status === 504) {
      throw new TimeoutError(String(body.message ?? "Processing timeout"));
    }

    if (status === 503) {
      throw new ServiceUnavailableError(
        String(body.error ?? "Service temporarily unavailable")
      );
    }

    throw new CanYouGrabItError(errorMsg, status);
  }
}

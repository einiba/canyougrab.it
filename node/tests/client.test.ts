import { CanYouGrabIt } from "../src/client";
import {
  AuthenticationError,
  RateLimitError,
  QuotaExceededError,
  ValidationError,
  TimeoutError,
  ServiceUnavailableError,
} from "../src/errors";

const SAMPLE_RESPONSE = {
  results: [
    {
      domain: "example.com",
      available: false,
      confidence: "high" as const,
      tld: "com",
      source: "cache" as const,
      checked_at: "2026-03-17T14:24:59+00:00",
      cache_age_seconds: 3821,
      registration: {
        registrar: "IANA",
        created_at: "1995-08-14T04:00:00+00:00",
        expires_at: "2025-08-13T04:00:00+00:00",
        updated_at: "2024-08-14T00:00:00+00:00",
      },
    },
    {
      domain: "my-cool-startup.io",
      available: true,
      confidence: "high" as const,
      tld: "io",
      source: "whois" as const,
      checked_at: "2026-03-17T15:01:12+00:00",
      cache_age_seconds: 0,
      registration: null,
    },
  ],
};

function mockFetch(status: number, body: unknown): jest.SpyInstance {
  return jest.spyOn(globalThis, "fetch").mockResolvedValue({
    ok: status >= 200 && status < 300,
    status,
    json: () => Promise.resolve(body),
    text: () => Promise.resolve(JSON.stringify(body)),
  } as Response);
}

describe("CanYouGrabIt", () => {
  let client: CanYouGrabIt;

  beforeEach(() => {
    client = new CanYouGrabIt("cyg_test_key_123");
  });

  afterEach(() => {
    jest.restoreAllMocks();
  });

  describe("checkBulk", () => {
    it("should return parsed results", async () => {
      mockFetch(200, SAMPLE_RESPONSE);

      const response = await client.checkBulk([
        "example.com",
        "my-cool-startup.io",
      ]);

      expect(response.results).toHaveLength(2);
      expect(response.results[0].domain).toBe("example.com");
      expect(response.results[0].available).toBe(false);
      expect(response.results[0].registration?.registrar).toBe("IANA");
      expect(response.results[1].domain).toBe("my-cool-startup.io");
      expect(response.results[1].available).toBe(true);
    });

    it("should send correct headers", async () => {
      const spy = mockFetch(200, { results: [] });

      await client.checkBulk(["test.com"]);

      expect(spy).toHaveBeenCalledWith(
        expect.stringContaining("/api/check/bulk"),
        expect.objectContaining({
          method: "POST",
          headers: expect.objectContaining({
            Authorization: "Bearer cyg_test_key_123",
            "Content-Type": "application/json",
          }),
        })
      );
    });

    it("should include verbose param when requested", async () => {
      mockFetch(200, { results: [], job_id: "abc" });

      await client.checkBulk(["test.com"], { verbose: true });

      expect(globalThis.fetch).toHaveBeenCalledWith(
        expect.stringContaining("verbose=true"),
        expect.any(Object)
      );
    });

    it("should throw on more than 100 domains", async () => {
      const domains = Array.from({ length: 101 }, (_, i) => `d${i}.com`);
      await expect(client.checkBulk(domains)).rejects.toThrow(
        "Maximum 100 domains"
      );
    });
  });

  describe("check", () => {
    it("should return a single result", async () => {
      mockFetch(200, {
        results: [
          {
            domain: "test.com",
            available: true,
            confidence: "high",
            tld: "com",
            source: "whois",
            checked_at: "2026-01-01T00:00:00+00:00",
            cache_age_seconds: 0,
            registration: null,
          },
        ],
      });

      const result = await client.check("test.com");
      expect(result.domain).toBe("test.com");
      expect(result.available).toBe(true);
    });
  });

  describe("isAvailable", () => {
    it("should return true for available domains", async () => {
      mockFetch(200, {
        results: [
          {
            domain: "free.io",
            available: true,
            confidence: "high",
            tld: "io",
            source: "whois",
            checked_at: "2026-01-01T00:00:00+00:00",
            cache_age_seconds: 0,
            registration: null,
          },
        ],
      });

      expect(await client.isAvailable("free.io")).toBe(true);
    });

    it("should return false for taken domains", async () => {
      mockFetch(200, {
        results: [
          {
            domain: "google.com",
            available: false,
            confidence: "high",
            tld: "com",
            source: "cache",
            checked_at: "2026-01-01T00:00:00+00:00",
            cache_age_seconds: 100,
            registration: { registrar: "MarkMonitor" },
          },
        ],
      });

      expect(await client.isAvailable("google.com")).toBe(false);
    });
  });

  describe("error handling", () => {
    it("should throw AuthenticationError on 401", async () => {
      mockFetch(401, { detail: "Invalid or revoked API key" });

      await expect(client.checkBulk(["test.com"])).rejects.toThrow(
        AuthenticationError
      );
    });

    it("should throw RateLimitError on 429 rate limit", async () => {
      mockFetch(429, {
        error: "Per-minute rate limit exceeded",
        message: "You have made 31 requests this minute.",
        retry_after_seconds: 15,
      });

      try {
        await client.checkBulk(["test.com"]);
        fail("Should have thrown");
      } catch (err) {
        expect(err).toBeInstanceOf(RateLimitError);
        expect((err as RateLimitError).retryAfterSeconds).toBe(15);
      }
    });

    it("should throw QuotaExceededError on 429 quota", async () => {
      mockFetch(429, {
        error: "Monthly quota exceeded",
        message: "You have used 500 of your 500 monthly domain lookups.",
        usage: { monthly_lookups: 500, monthly_limit: 500 },
      });

      try {
        await client.checkBulk(["test.com"]);
        fail("Should have thrown");
      } catch (err) {
        expect(err).toBeInstanceOf(QuotaExceededError);
        expect((err as QuotaExceededError).monthlyLookups).toBe(500);
      }
    });

    it("should throw ValidationError on 400", async () => {
      mockFetch(400, { error: "Provide a domains array" });

      await expect(client.checkBulk(["test.com"])).rejects.toThrow(
        ValidationError
      );
    });

    it("should throw TimeoutError on 504", async () => {
      mockFetch(504, {
        error: "Processing timeout",
        message: "Results were not ready within 45 seconds.",
      });

      await expect(client.checkBulk(["test.com"])).rejects.toThrow(
        TimeoutError
      );
    });

    it("should throw ServiceUnavailableError on 503", async () => {
      mockFetch(503, { error: "Service temporarily unavailable" });

      await expect(client.checkBulk(["test.com"])).rejects.toThrow(
        ServiceUnavailableError
      );
    });
  });

  describe("usage", () => {
    it("should return usage info", async () => {
      jest.spyOn(globalThis, "fetch").mockResolvedValue({
        ok: true,
        status: 200,
        json: () =>
          Promise.resolve({
            plan: "free",
            lookups_today: 42,
            lookups_limit: 500,
            period: "monthly",
          }),
      } as Response);

      const info = await client.usage();
      expect(info.plan).toBe("free");
      expect(info.lookups_today).toBe(42);
    });
  });
});

/**
 * Custom error classes for the canyougrab.it API client.
 */

/** Base error for all canyougrabit errors. */
export class CanYouGrabItError extends Error {
  public statusCode?: number;

  constructor(message: string, statusCode?: number) {
    super(message);
    this.name = "CanYouGrabItError";
    this.statusCode = statusCode;
  }
}

/** Raised when the API key is missing, invalid, or revoked (401). */
export class AuthenticationError extends CanYouGrabItError {
  constructor(message: string) {
    super(message, 401);
    this.name = "AuthenticationError";
  }
}

/** Raised when per-minute rate limit is exceeded (429). */
export class RateLimitError extends CanYouGrabItError {
  public retryAfterSeconds?: number;

  constructor(message: string, retryAfterSeconds?: number) {
    super(message, 429);
    this.name = "RateLimitError";
    this.retryAfterSeconds = retryAfterSeconds;
  }
}

/** Raised when the monthly lookup quota is exceeded (429). */
export class QuotaExceededError extends CanYouGrabItError {
  public monthlyLookups?: number;
  public monthlyLimit?: number;

  constructor(
    message: string,
    monthlyLookups?: number,
    monthlyLimit?: number
  ) {
    super(message, 429);
    this.name = "QuotaExceededError";
    this.monthlyLookups = monthlyLookups;
    this.monthlyLimit = monthlyLimit;
  }
}

/** Raised when the request body is invalid (400 or 422). */
export class ValidationError extends CanYouGrabItError {
  constructor(message: string, statusCode: number = 400) {
    super(message, statusCode);
    this.name = "ValidationError";
  }
}

/** Raised when processing exceeds the 45-second server timeout (504). */
export class TimeoutError extends CanYouGrabItError {
  constructor(message: string) {
    super(message, 504);
    this.name = "TimeoutError";
  }
}

/** Raised when the API is temporarily unavailable (503). */
export class ServiceUnavailableError extends CanYouGrabItError {
  constructor(message: string) {
    super(message, 503);
    this.name = "ServiceUnavailableError";
  }
}

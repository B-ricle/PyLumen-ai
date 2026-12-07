"""Decides whether to retry. Reads `retryable` from the result dict and
enforces MAX_ATTEMPTS and TOTAL_TIME_LIMIT_SECONDS."""

import time

import config


def run_with_retries(attempt_fn):
    """Call attempt_fn(attempt_number) until it succeeds or we must stop.

    Returns the list of results, one per attempt; the last one is final.
    """
    start = time.monotonic()
    results = []
    attempt = 0
    while True:
        attempt += 1
        result = attempt_fn(attempt)
        results.append(result)

        if result["ok"] or not result["retryable"] or attempt >= config.MAX_ATTEMPTS:
            return results

        wait = result.get("retry_after_s") or 2 ** (attempt - 1)  # 1s, 2s, 4s...
        # Only retry if a full call could still finish inside the total limit.
        elapsed = time.monotonic() - start
        if elapsed + wait + config.CALL_TIMEOUT_SECONDS > config.TOTAL_TIME_LIMIT_SECONDS:
            return results
        time.sleep(wait)

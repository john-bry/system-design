"""
Rate Limiter Implementations

Common algorithms for API rate limiting:
1. Token Bucket - Allows bursts, smooth average rate
2. Sliding Window Counter - Accurate, memory efficient
3. Fixed Window Counter - Simple, potential boundary issues

Use cases:
- API throttling
- DDoS protection
- Resource allocation
"""

import time
from abc import ABC, abstractmethod
from collections import defaultdict
from threading import Lock


class RateLimiter(ABC):
    """Abstract base class for rate limiters."""

    @abstractmethod
    def allow_request(self, key: str) -> bool:
        """Check if a request should be allowed."""
        pass


class TokenBucket(RateLimiter):
    """
    Token Bucket Algorithm

    Tokens are added at a fixed rate. Each request consumes one token.
    If no tokens available, request is rejected.

    Pros:
    - Allows bursts up to bucket capacity
    - Smooth average rate
    - Memory efficient

    Cons:
    - Slightly more complex than fixed window

    Time: O(1)
    Space: O(N) where N = number of unique keys

    Example:
        limiter = TokenBucket(capacity=10, refill_rate=1)  # 10 burst, 1/sec

        for i in range(15):
            if limiter.allow_request("user:123"):
                print(f"Request {i}: Allowed")
            else:
                print(f"Request {i}: Denied")
    """

    def __init__(self, capacity: int, refill_rate: float):
        """
        Args:
            capacity: Maximum tokens (burst size)
            refill_rate: Tokens added per second
        """
        self.capacity = capacity
        self.refill_rate = refill_rate
        self.buckets: dict[str, dict] = {}
        self.lock = Lock()

    def allow_request(self, key: str) -> bool:
        with self.lock:
            now = time.time()

            # Initialize bucket if new key
            if key not in self.buckets:
                self.buckets[key] = {
                    "tokens": self.capacity,
                    "last_refill": now
                }

            bucket = self.buckets[key]

            # Refill tokens based on time elapsed
            elapsed = now - bucket["last_refill"]
            refill = elapsed * self.refill_rate
            bucket["tokens"] = min(self.capacity, bucket["tokens"] + refill)
            bucket["last_refill"] = now

            # Check if we have a token
            if bucket["tokens"] >= 1:
                bucket["tokens"] -= 1
                return True

            return False

    def get_tokens(self, key: str) -> float:
        """Get current token count for a key."""
        with self.lock:
            if key not in self.buckets:
                return self.capacity
            return self.buckets[key]["tokens"]


class SlidingWindowCounter(RateLimiter):
    """
    Sliding Window Counter Algorithm

    Combines current and previous window counts with a weighted average.
    More accurate than fixed window, more efficient than sliding log.

    Pros:
    - No boundary spike issue
    - Memory efficient
    - Good accuracy

    Cons:
    - Approximate (but very close)

    Time: O(1)
    Space: O(N) where N = number of unique keys

    Example:
        limiter = SlidingWindowCounter(limit=100, window_seconds=60)

        if limiter.allow_request("api_key:abc123"):
            process_request()
        else:
            return_429()
    """

    def __init__(self, limit: int, window_seconds: int):
        """
        Args:
            limit: Maximum requests per window
            window_seconds: Window duration in seconds
        """
        self.limit = limit
        self.window_seconds = window_seconds
        self.windows: dict[str, dict] = {}
        self.lock = Lock()

    def allow_request(self, key: str) -> bool:
        with self.lock:
            now = time.time()
            current_window = int(now // self.window_seconds)
            window_position = (now % self.window_seconds) / self.window_seconds

            # Initialize if new key
            if key not in self.windows:
                self.windows[key] = {
                    "current_window": current_window,
                    "current_count": 0,
                    "previous_count": 0
                }

            window = self.windows[key]

            # Update windows if we've moved to a new one
            if current_window > window["current_window"]:
                if current_window == window["current_window"] + 1:
                    # Moved to next window
                    window["previous_count"] = window["current_count"]
                else:
                    # Skipped windows
                    window["previous_count"] = 0
                window["current_count"] = 0
                window["current_window"] = current_window

            # Calculate weighted count
            weighted_count = (
                window["previous_count"] * (1 - window_position) +
                window["current_count"]
            )

            if weighted_count < self.limit:
                window["current_count"] += 1
                return True

            return False

    def get_count(self, key: str) -> float:
        """Get current weighted count for a key."""
        with self.lock:
            if key not in self.windows:
                return 0

            now = time.time()
            window_position = (now % self.window_seconds) / self.window_seconds
            window = self.windows[key]

            return (
                window["previous_count"] * (1 - window_position) +
                window["current_count"]
            )


class FixedWindowCounter(RateLimiter):
    """
    Fixed Window Counter Algorithm

    Counts requests in fixed time windows. Simple but has boundary issues.

    Pros:
    - Very simple
    - Memory efficient

    Cons:
    - Boundary spike: 2x limit possible at window edges

    Time: O(1)
    Space: O(N) where N = number of unique keys

    Example:
        limiter = FixedWindowCounter(limit=100, window_seconds=60)
    """

    def __init__(self, limit: int, window_seconds: int):
        self.limit = limit
        self.window_seconds = window_seconds
        self.windows: dict[str, dict] = {}
        self.lock = Lock()

    def allow_request(self, key: str) -> bool:
        with self.lock:
            now = time.time()
            current_window = int(now // self.window_seconds)

            if key not in self.windows:
                self.windows[key] = {
                    "window": current_window,
                    "count": 0
                }

            window = self.windows[key]

            # Reset if new window
            if current_window > window["window"]:
                window["window"] = current_window
                window["count"] = 0

            if window["count"] < self.limit:
                window["count"] += 1
                return True

            return False


class DistributedRateLimiter:
    """
    Distributed Rate Limiter using Redis (pseudocode)

    For production, use Redis with Lua scripts for atomicity.

    Lua script for token bucket:
    ```lua
    local key = KEYS[1]
    local capacity = tonumber(ARGV[1])
    local rate = tonumber(ARGV[2])
    local now = tonumber(ARGV[3])

    local bucket = redis.call('HMGET', key, 'tokens', 'last_refill')
    local tokens = tonumber(bucket[1]) or capacity
    local last_refill = tonumber(bucket[2]) or now

    -- Refill
    local elapsed = now - last_refill
    tokens = math.min(capacity, tokens + elapsed * rate)

    -- Consume
    if tokens >= 1 then
        tokens = tokens - 1
        redis.call('HMSET', key, 'tokens', tokens, 'last_refill', now)
        redis.call('EXPIRE', key, 3600)
        return 1
    end
    return 0
    ```
    """
    pass


# Example usage and demonstration
if __name__ == "__main__":
    print("=== Token Bucket Demo ===")
    token_limiter = TokenBucket(capacity=5, refill_rate=1)

    # Burst of requests
    print("\nBurst of 7 requests:")
    for i in range(7):
        allowed = token_limiter.allow_request("user:1")
        tokens = token_limiter.get_tokens("user:1")
        print(f"  Request {i+1}: {'✓' if allowed else '✗'} (tokens: {tokens:.1f})")

    # Wait for refill
    print("\nWaiting 3 seconds for refill...")
    time.sleep(3)

    print("\n3 more requests after waiting:")
    for i in range(3):
        allowed = token_limiter.allow_request("user:1")
        tokens = token_limiter.get_tokens("user:1")
        print(f"  Request {i+1}: {'✓' if allowed else '✗'} (tokens: {tokens:.1f})")

    print("\n=== Sliding Window Counter Demo ===")
    window_limiter = SlidingWindowCounter(limit=5, window_seconds=10)

    print("\n5 requests (should all pass):")
    for i in range(5):
        allowed = window_limiter.allow_request("user:2")
        count = window_limiter.get_count("user:2")
        print(f"  Request {i+1}: {'✓' if allowed else '✗'} (count: {count:.1f})")

    print("\n2 more requests (should fail):")
    for i in range(2):
        allowed = window_limiter.allow_request("user:2")
        count = window_limiter.get_count("user:2")
        print(f"  Request {i+1}: {'✓' if allowed else '✗'} (count: {count:.1f})")

# Rate Limiter

Design a distributed rate limiting system for API throttling.

## 1. Requirements

### Functional
- Limit requests per user/IP/API key
- Support different limits for different APIs
- Return appropriate error when limit exceeded
- Support multiple time windows (per second, minute, hour)

### Non-Functional
- Low latency (<10ms overhead)
- Highly available
- Accurate limiting (minimal false positives)
- Distributed (work across multiple servers)

### Scale
- 1M active users
- 10K requests/second peak
- Sub-millisecond limit checking

## 2. Estimation

### Traffic
- 10K requests/second
- Each request needs 1-2 Redis operations
- **20K Redis ops/second**

### Storage
- Per user: ~100 bytes (counters, timestamps)
- 1M users: **100MB** (fits in memory)

## 3. High-Level Design

```mermaid
graph LR
    Client --> LB[Load Balancer]
    LB --> RL[Rate Limiter]
    RL --> Redis[(Redis Cluster)]
    RL -->|allowed| API[API Server]
    RL -->|denied| 429[429 Response]
```

### Where to Place Rate Limiter

| Location | Pros | Cons |
|----------|------|------|
| Client-side | Reduces server load | Can be bypassed |
| Server-side | Full control | Per-server limits |
| Middleware/Gateway | Centralized | Single point of failure |

**Recommendation**: API Gateway or dedicated middleware

### API Design

```
Request Headers (incoming):
X-User-Id: 12345
X-API-Key: abc123

Response Headers (rate limit info):
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1640000000
Retry-After: 60  (on 429)
```

## 4. Deep Dive

### Rate Limiting Algorithms

#### Token Bucket

```
┌─────────────────────┐
│ Bucket (capacity=10)│
│ ●●●●●●●○○○         │  ← Tokens consumed on request
│                     │  ← Tokens added at fixed rate
└─────────────────────┘
```

```python
# Pseudocode
def allow_request(user_id):
    bucket = get_bucket(user_id)
    refill_tokens(bucket)  # Add tokens based on time elapsed
    if bucket.tokens >= 1:
        bucket.tokens -= 1
        return True
    return False
```

**Pros**: Allows bursts, smooth rate limiting
**Cons**: Requires storing last refill time

#### Leaky Bucket

```
     Requests
        ↓
    ┌───────┐
    │ Queue │  ← Fixed size queue
    └───┬───┘
        ↓ (constant rate)
    [Process]
```

**Pros**: Smooth output rate
**Cons**: Recent requests may wait, no bursts

#### Fixed Window Counter

```
Window 1 (00:00-00:59)    Window 2 (01:00-01:59)
[████████░░] 8/10         [██░░░░░░░░] 2/10
```

**Pros**: Simple, memory efficient
**Cons**: Spike at window boundaries (2x limit possible)

#### Sliding Window Log

```
Timestamps: [0:00:45, 0:00:52, 0:01:02, 0:01:15]
                              ↑ current time
Window: last 60 seconds
Count: 3 requests (0:00:52 expired)
```

**Pros**: Accurate
**Cons**: Memory intensive (stores all timestamps)

#### Sliding Window Counter

Hybrid approach:
```
Previous window: 8 requests
Current window: 2 requests
Time into current: 25%

Weighted count = 8 * 0.75 + 2 = 8 requests
```

**Pros**: Memory efficient, smooth
**Cons**: Approximate (but good enough)

### Recommended: Token Bucket with Redis

```lua
-- Redis Lua script (atomic)
local key = KEYS[1]
local capacity = tonumber(ARGV[1])
local rate = tonumber(ARGV[2])
local now = tonumber(ARGV[3])

local bucket = redis.call('HMGET', key, 'tokens', 'last_refill')
local tokens = tonumber(bucket[1]) or capacity
local last_refill = tonumber(bucket[2]) or now

-- Refill tokens
local elapsed = now - last_refill
local refill = elapsed * rate
tokens = math.min(capacity, tokens + refill)

-- Try to consume
if tokens >= 1 then
    tokens = tokens - 1
    redis.call('HMSET', key, 'tokens', tokens, 'last_refill', now)
    redis.call('EXPIRE', key, 3600)
    return 1  -- allowed
else
    return 0  -- denied
end
```

### Distributed Rate Limiting

#### Challenge
Multiple API servers need consistent view of rate limits.

#### Solutions

**1. Centralized (Redis)**
```mermaid
graph LR
    API1[API Server 1] --> Redis
    API2[API Server 2] --> Redis
    API3[API Server 3] --> Redis
```
- Single source of truth
- Slight latency overhead

**2. Local + Sync**
- Each server has local counter
- Periodically sync to central store
- Less accurate, lower latency

**3. Sticky Sessions**
- Route user to same server
- Local rate limiting works
- Uneven distribution possible

### Database Schema (for rules)

```sql
CREATE TABLE rate_limit_rules (
    id SERIAL PRIMARY KEY,
    api_path VARCHAR(255),
    user_tier VARCHAR(50),  -- 'free', 'pro', 'enterprise'
    requests_per_second INT,
    requests_per_minute INT,
    requests_per_hour INT,
    burst_capacity INT
);
```

### Handling Failures

**Redis unavailable?**
1. **Fail open**: Allow all requests (risk of overload)
2. **Fail closed**: Deny all requests (availability impact)
3. **Local fallback**: Use in-memory limits temporarily

**Recommendation**: Fail open with alerting, plus local fallback

## 5. Scaling Considerations

### Redis Cluster
- Shard by user_id
- Each shard handles subset of users
- 6-node cluster for HA

### Multiple Data Centers
- Option 1: Global limit (sync across DCs)
- Option 2: Per-DC limit (simpler, less accurate)

### Hot Users
- Heavy users might overload single Redis shard
- Solution: Distribute user's keys across shards

## Trade-offs & Alternatives

| Decision | Choice | Alternative |
|----------|--------|-------------|
| Algorithm | Token bucket | Sliding window counter |
| Storage | Redis Cluster | Local + gossip protocol |
| Failure mode | Fail open | Fail closed |
| Granularity | Per-user | Per-IP, per-API-key |

## Interview Tips

1. Clarify requirements: "Per user or per IP? Multiple time windows?"
2. Discuss algorithms: "Token bucket allows bursts, which is usually desirable"
3. Address distribution: "Redis gives us a consistent view across all servers"
4. Handle failures: "If Redis is down, I'd fail open with local fallback"
5. Consider fairness: "Heavy users shouldn't affect others' limits"

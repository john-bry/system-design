# Caching

Storing frequently accessed data in fast storage to reduce latency and database load.

## Cache Layers

```mermaid
graph LR
    C[Client] --> CDN
    CDN --> LB[Load Balancer]
    LB --> App[Application]
    App --> Cache[(Redis)]
    Cache -.->|miss| DB[(Database)]
    App --> DB
```

| Layer | What to Cache | Latency |
|-------|---------------|---------|
| Browser | Static assets, API responses | 0ms |
| CDN | Static files, images, videos | 10-50ms |
| Application | Session data, computed results | 1-5ms |
| Database | Query results (query cache) | <1ms |

## Caching Strategies

### Read Strategies

**Cache-Aside (Lazy Loading)**
```
1. Check cache
2. If miss, read from DB
3. Write to cache
4. Return data
```
- Pros: Only caches what's needed
- Cons: Cache miss penalty, stale data possible

**Read-Through**
```
1. Always read from cache
2. Cache fetches from DB on miss
```
- Pros: Simpler application code
- Cons: Cache must understand data source

### Write Strategies

**Write-Through**
- Write to cache AND database synchronously
- Pros: Cache always consistent
- Cons: Write latency, cache may hold unused data

**Write-Behind (Write-Back)**
- Write to cache, async write to database
- Pros: Fast writes
- Cons: Data loss risk, complexity

**Write-Around**
- Write directly to database, skip cache
- Pros: Avoids cache pollution
- Cons: Cache miss on subsequent reads

## Cache Invalidation

> "There are only two hard things in Computer Science: cache invalidation and naming things."

### Strategies

| Strategy | How | When to Use |
|----------|-----|-------------|
| TTL | Expire after time | Data that can be stale |
| Event-based | Invalidate on write | Strong consistency needs |
| Version keys | Include version in key | Immutable data |

### Common Patterns
- **TTL**: Set expiration (e.g., 5 minutes)
- **Explicit delete**: Remove key on update
- **Refresh-ahead**: Proactively refresh before expiry

## Eviction Policies

When cache is full, what to remove?

| Policy | Description | Use Case |
|--------|-------------|----------|
| LRU | Least Recently Used | General purpose |
| LFU | Least Frequently Used | Long-term popular items |
| FIFO | First In First Out | Simple, time-based |
| Random | Random eviction | When access is uniform |

## Trade-offs

| Choice | Pros | Cons |
|--------|------|------|
| Cache-aside | Flexible, resilient | Stale data, miss penalty |
| Write-through | Consistent | Slow writes |
| Write-behind | Fast writes | Data loss risk |
| Long TTL | High hit rate | More stale data |
| Short TTL | Fresher data | More DB load |

## Interview Talking Points

1. **Identify what to cache**: "I'd cache user profile data since it's read frequently but updated rarely"
2. **Consistency vs performance**: "With a 5-minute TTL, we trade some staleness for reduced DB load"
3. **Invalidation strategy**: "On profile update, I'd explicitly delete the cache key"
4. **Cache stampede**: "I'd use request coalescing or probabilistic early expiration to prevent thundering herd"

## Numbers to Know

- Redis: 100K+ ops/second
- Memcached: 200K+ ops/second
- Cache hit latency: <1ms
- Database latency: 5-50ms
- Good cache hit ratio: >95%

# URL Shortener

Design a URL shortening service like TinyURL or bit.ly.

## 1. Requirements

### Functional
- Shorten a long URL → short URL
- Redirect short URL → original URL
- Optional: Custom short URLs
- Optional: Analytics (click count)
- Optional: Expiration

### Non-Functional
- High availability (reads are critical)
- Low latency redirection (<100ms)
- Short URLs should be unpredictable

### Scale
- 100M URLs created per month
- 10:1 read:write ratio → 1B redirects/month
- Store for 5 years

## 2. Estimation

### Traffic
- Writes: 100M / (30 × 24 × 3600) ≈ **40 writes/sec**
- Reads: 40 × 10 = **400 reads/sec**
- Peak: 400 × 10 = **4,000 reads/sec**

### Storage
- Each URL record: ~500 bytes
- 5 years: 100M × 12 × 5 = 6B URLs
- Storage: 6B × 500B = **3TB**

### Short URL Length
- 6 characters, base62: 62^6 = 56B possibilities ✓
- 7 characters for safety margin

## 3. High-Level Design

```mermaid
graph LR
    subgraph Write Path
        C1[Client] --> API[API Server]
        API --> KG[Key Generator]
        API --> DB[(Database)]
    end

    subgraph Read Path
        C2[Client] --> LB[Load Balancer]
        LB --> Cache[(Redis)]
        Cache -.->|miss| DB
        LB --> Redirect[301/302]
    end
```

### API Design

```
POST /shorten
Request:  { "long_url": "https://example.com/very/long/path" }
Response: { "short_url": "https://tiny.url/abc123" }

GET /{short_code}
Response: 301 Redirect to original URL
```

### Core Components
1. **API Servers**: Handle shortening requests
2. **Key Generator**: Create unique short codes
3. **Database**: Store URL mappings
4. **Cache**: Speed up redirects
5. **Load Balancer**: Distribute traffic

## 4. Deep Dive

### Key Generation Approaches

| Approach | Pros | Cons |
|----------|------|------|
| Hash (MD5/SHA) | Simple, deterministic | Collisions, length |
| Counter + Base62 | No collisions | Sequential, predictable |
| Pre-generated keys | Fast, no collisions | Coordination needed |
| UUID | Simple | Too long (36 chars) |

**Recommended**: Pre-generated keys with Key Generation Service (KGS)

```mermaid
graph LR
    KGS[Key Generation Service]
    KGS --> Used[(Used Keys DB)]
    KGS --> Unused[(Unused Keys DB)]
    API --> KGS
```

- KGS pre-generates keys and marks as used when assigned
- Multiple API servers get keys from KGS
- If KGS fails, servers can have local key buffer

### Database Schema

```sql
CREATE TABLE urls (
    short_code VARCHAR(7) PRIMARY KEY,
    long_url TEXT NOT NULL,
    user_id BIGINT,
    created_at TIMESTAMP,
    expires_at TIMESTAMP,
    click_count BIGINT DEFAULT 0
);

CREATE INDEX idx_user_id ON urls(user_id);
CREATE INDEX idx_expires ON urls(expires_at);
```

**Database choice**: NoSQL (DynamoDB/Cassandra)
- Simple key-value lookups
- High read throughput
- Easy horizontal scaling

### Caching Strategy

- **What to cache**: short_code → long_url mapping
- **Cache size**: 20% of daily traffic (hot URLs)
- **Eviction**: LRU
- **TTL**: 24 hours

```
Daily reads: 400 × 86400 = 34M
Cache 20%: ~7M entries × 500B = 3.5GB (fits in memory)
```

### Redirect: 301 vs 302

| Code | Type | Browser Caches | Use Case |
|------|------|----------------|----------|
| 301 | Permanent | Yes | SEO, less server load |
| 302 | Temporary | No | Analytics (track every click) |

**Recommendation**: 302 if tracking clicks, 301 otherwise

### Analytics (Optional)

```mermaid
graph LR
    Redirect --> Kafka[Message Queue]
    Kafka --> Analytics[Analytics Service]
    Analytics --> ClickDB[(Click Store)]
```

- Async processing via message queue
- Don't slow down redirects

## 5. Scaling Considerations

### Database Sharding
- Shard by short_code (hash-based)
- Even distribution guaranteed

### Geographic Distribution
- Deploy in multiple regions
- Route users to nearest datacenter
- Replicate data across regions

### High Availability
- Multiple API server replicas
- Database replication
- Cache replication (Redis Cluster)
- KGS backup instances

## Trade-offs & Alternatives

| Decision | Choice | Alternative |
|----------|--------|-------------|
| Key generation | Pre-generated | Hash + collision check |
| Database | NoSQL | SQL with read replicas |
| Cache | Redis | Memcached |
| Redirect | 302 | 301 (if no analytics) |

## Interview Tips

1. Start with clarifying: "Should we support custom URLs? Analytics?"
2. Calculate scale early: "At 100M URLs/month..."
3. Justify key generation: "Pre-generated keys avoid collisions and are fast"
4. Don't forget caching: "Hot URLs should be cached for low latency"
5. Consider security: "Rate limiting to prevent abuse"

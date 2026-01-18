# Estimation Cheatsheet

Numbers every engineer should know for back-of-envelope calculations.

---

## Time Conversions

| Period | Seconds |
|--------|---------|
| 1 minute | 60 |
| 1 hour | 3,600 |
| 1 day | 86,400 (~100K) |
| 1 month | 2.6M (~2.5M) |
| 1 year | 31.5M (~30M) |

**Quick math**: 1 day ≈ 100K seconds

---

## Data Size Units

| Unit | Bytes | Practical Size |
|------|-------|----------------|
| 1 KB | 1,000 | Tweet, small JSON |
| 1 MB | 1,000,000 | Photo, short audio |
| 1 GB | 10^9 | Movie, 1 hour video |
| 1 TB | 10^12 | 1,000 movies |
| 1 PB | 10^15 | Large company's data |

**Memory tip**: Each level is 1,000x (use 1,024 for precision)

---

## Latency Numbers

| Operation | Time |
|-----------|------|
| L1 cache reference | 1 ns |
| L2 cache reference | 4 ns |
| Main memory reference | 100 ns |
| SSD random read | 16 μs |
| HDD seek | 2 ms |
| Round trip same datacenter | 0.5 ms |
| Round trip CA → Netherlands | 150 ms |

**Key insight**: Memory is 10,000x faster than disk

---

## Throughput Numbers

| System | Throughput |
|--------|------------|
| HDD sequential | 100 MB/s |
| SSD sequential | 500 MB/s |
| 1 Gbps network | 125 MB/s |
| 10 Gbps network | 1.25 GB/s |
| Single Redis instance | 100K ops/s |
| Single MySQL instance | 10K-50K QPS |
| Single server (simple API) | 1K-10K req/s |

---

## Availability Numbers

| Availability | Downtime/Year | Downtime/Month |
|--------------|---------------|----------------|
| 99% (two 9s) | 3.65 days | 7.3 hours |
| 99.9% (three 9s) | 8.76 hours | 43.8 minutes |
| 99.99% (four 9s) | 52.6 minutes | 4.4 minutes |
| 99.999% (five 9s) | 5.26 minutes | 26 seconds |

**Rule of thumb**: Each additional 9 is 10x harder

---

## Common Data Sizes

| Item | Size |
|------|------|
| UUID | 36 bytes |
| MD5 hash | 32 bytes (hex) |
| SHA256 hash | 64 bytes (hex) |
| IPv4 address | 4 bytes |
| IPv6 address | 16 bytes |
| Timestamp | 8 bytes |
| Tweet (max) | 280 chars ≈ 280 bytes |
| Average web page | 2 MB |
| JPEG image | 100 KB - 2 MB |
| 1 minute video (720p) | 50-100 MB |

---

## Database Row Sizes

| Type | Typical Size |
|------|--------------|
| User record | 500 bytes - 1 KB |
| Tweet/post | 1 KB |
| Order record | 1-2 KB |
| Log entry | 200-500 bytes |
| Session | 1 KB |

---

## Traffic Estimation Template

```
Given:
- X million DAU
- Y actions per user per day

Calculations:
- Total daily actions = X × Y = Z million
- Requests per second = Z / 86,400 ≈ Z / 100K
- Peak (10x average) = result × 10
```

### Example: Twitter-like System
```
- 300M DAU
- 10 feed views per day
- Total: 3B requests/day
- QPS: 3B / 86,400 ≈ 35K req/s
- Peak: 350K req/s
```

---

## Storage Estimation Template

```
Given:
- X million new records per day
- Y bytes per record
- Z years retention

Calculations:
- Daily storage = X × Y
- Yearly storage = Daily × 365
- Total storage = Yearly × Z
```

### Example: URL Shortener
```
- 100M URLs/month = 3.3M/day
- 500 bytes per URL record
- 5 years retention

- Daily: 3.3M × 500B = 1.65 GB/day
- Yearly: 1.65 × 365 = 600 GB/year
- 5 years: 600 × 5 = 3 TB
```

---

## Bandwidth Estimation Template

```
Given:
- X requests per second
- Y KB average request size
- Z KB average response size

Calculations:
- Incoming: X × Y KB/s
- Outgoing: X × Z KB/s
- Total: Incoming + Outgoing
```

---

## Server Estimation

| Metric | Single Server Capacity |
|--------|------------------------|
| Web server (simple) | 1K-10K req/s |
| API server (complex) | 100-1K req/s |
| Database (reads) | 10K-100K QPS |
| Cache (Redis) | 100K ops/s |
| WebSocket connections | 10K-50K |

```
Servers needed = Total requests / Capacity per server
(Add redundancy factor: typically 2-3x)
```

---

## Quick Reference Formulas

**Requests per second from DAU**:
```
QPS = (DAU × actions_per_day) / 86,400
```

**Storage from messages**:
```
Storage = messages_per_day × size × retention_days
```

**Cache size (20% hot data)**:
```
Cache = Total_data × 0.2
```

**Bandwidth**:
```
Bandwidth (MB/s) = QPS × response_size (KB) / 1000
```

---

## Powers of 2

| Power | Value | Approx |
|-------|-------|--------|
| 2^10 | 1,024 | ~1 thousand |
| 2^20 | 1,048,576 | ~1 million |
| 2^30 | 1,073,741,824 | ~1 billion |
| 2^32 | 4.3 billion | IPv4 addresses |
| 2^64 | 18 quintillion | Enough for anything |

---

## Interview Tips

1. **Round aggressively**: 86,400 → 100,000. Close enough.
2. **State assumptions**: "Assuming average post is 1KB..."
3. **Sanity check**: Does the answer seem reasonable?
4. **Show your work**: Write calculations, don't just state answers
5. **Use powers of 10**: Easier mental math

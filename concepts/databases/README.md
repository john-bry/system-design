# Databases

Choosing and scaling data storage for your system.

## SQL vs NoSQL

| Aspect | SQL (Relational) | NoSQL |
|--------|------------------|-------|
| Schema | Fixed, structured | Flexible, dynamic |
| Scaling | Vertical (sharding is hard) | Horizontal (built-in) |
| Joins | Native support | Application-level |
| ACID | Full support | Varies (often eventual) |
| Use cases | Transactions, complex queries | Scale, flexible schema |

### When to Use SQL
- Financial transactions (ACID required)
- Complex relationships (joins)
- Data integrity is critical
- Well-defined schema

### When to Use NoSQL
- High write throughput
- Flexible/evolving schema
- Horizontal scaling needed
- Simple access patterns

## NoSQL Types

| Type | Examples | Best For |
|------|----------|----------|
| Document | MongoDB, CouchDB | JSON-like data, varying structure |
| Key-Value | Redis, DynamoDB | Caching, sessions, simple lookups |
| Wide-Column | Cassandra, HBase | Time-series, high write volume |
| Graph | Neo4j, Neptune | Relationships, social networks |

## Replication

```mermaid
graph LR
    subgraph Replication
        P[(Primary)]
        R1[(Replica 1)]
        R2[(Replica 2)]
        P -->|sync/async| R1
        P -->|sync/async| R2
    end
    W[Writes] --> P
    R[Reads] --> R1
    R --> R2
```

### Sync vs Async Replication
- **Synchronous**: Strong consistency, higher latency
- **Asynchronous**: Lower latency, potential data loss

## Sharding (Partitioning)

Splitting data across multiple databases.

### Sharding Strategies
1. **Hash-based**: `shard = hash(key) % num_shards`
2. **Range-based**: A-M on shard 1, N-Z on shard 2
3. **Directory-based**: Lookup table maps keys to shards

### Shard Key Selection
Good shard key has:
- High cardinality (many unique values)
- Even distribution
- Commonly queried

**Example**: User ID (good), Country (bad - uneven)

## Trade-offs

| Choice | Pros | Cons |
|--------|------|------|
| SQL | ACID, joins, mature tooling | Scaling challenges |
| NoSQL | Scalability, flexibility | Less consistency |
| Read replicas | Scale reads | Replication lag |
| Sharding | Scale writes | Complexity, cross-shard queries |

## Interview Talking Points

1. **Start with requirements**: "What are the access patterns? Read-heavy or write-heavy?"
2. **Justify choice**: "I'd use PostgreSQL here because we need transactions and complex queries"
3. **Acknowledge trade-offs**: "NoSQL gives us scale, but we lose ACID guarantees"
4. **Sharding last resort**: "I'd try read replicas first before sharding - sharding adds significant complexity"

## Numbers to Know

- Single PostgreSQL: ~10K-50K QPS (queries per second)
- Single MongoDB: ~20K-80K QPS
- Replication lag: 10ms-1s (async)
- Single row lookup: <1ms (indexed)

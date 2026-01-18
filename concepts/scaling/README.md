# Scaling

How to handle increasing load on a system.

## Vertical vs Horizontal Scaling

| Aspect | Vertical (Scale Up) | Horizontal (Scale Out) |
|--------|---------------------|------------------------|
| Approach | Bigger machine | More machines |
| Cost | Expensive, diminishing returns | Commodity hardware |
| Limit | Hardware ceiling | Theoretically unlimited |
| Complexity | Simple | Requires distribution |
| Downtime | Usually required | Zero downtime possible |

## Horizontal Scaling Strategies

### Stateless Services
```mermaid
graph LR
    LB[Load Balancer]
    LB --> S1[Server 1]
    LB --> S2[Server 2]
    LB --> S3[Server 3]
    S1 --> DB[(Database)]
    S2 --> DB
    S3 --> DB
```

**Key principle**: Any server can handle any request. State lives in database/cache.

### Stateful Services
When state must live on specific servers (websockets, gaming):
- Sticky sessions (route user to same server)
- Consistent hashing (predictable routing)
- State replication (sync across servers)

## Database Scaling

### Read Replicas
- Primary handles writes
- Replicas handle reads
- Good for read-heavy workloads (90%+ reads)

### Sharding
- Split data across multiple databases
- Shard key determines which shard holds data
- Challenges: cross-shard queries, rebalancing

## Trade-offs

| Choice | Pros | Cons |
|--------|------|------|
| Vertical first | Simple, no code changes | Hard limit, expensive |
| Horizontal first | Future-proof | Over-engineering early |
| Stateless | Easy to scale | Session management complexity |
| Stateful | Simpler code | Scaling complexity |

## Interview Talking Points

1. **Always start simple**: "I'd start with vertical scaling, then move to horizontal when we hit limits"
2. **Identify bottlenecks**: "First, I'd identify whether CPU, memory, or I/O is the bottleneck"
3. **Stateless preference**: "I prefer stateless services because they're easier to scale horizontally"
4. **Database as bottleneck**: "Database is often the hardest to scale - consider read replicas before sharding"

## Numbers to Know

- Single server: ~1K-10K requests/second (depends on complexity)
- Read replica lag: 10-100ms typically
- Vertical limit: ~100 cores, ~1TB RAM (cloud instances)

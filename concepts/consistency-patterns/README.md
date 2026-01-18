# Consistency Patterns

Trade-offs between consistency, availability, and performance in distributed systems.

## CAP Theorem

In a distributed system, you can only guarantee 2 of 3:

```
        Consistency
           /\
          /  \
         /    \
        /  CA  \
       /________\
      /\        /\
     /  \  CP  /  \
    / AP \    /    \
   /______\  /______\
Availability    Partition
                Tolerance
```

- **Consistency**: Every read receives the most recent write
- **Availability**: Every request receives a response
- **Partition Tolerance**: System works despite network partitions

### Reality: CP vs AP
Partitions happen, so choose:
- **CP**: Sacrifice availability for consistency (banking)
- **AP**: Sacrifice consistency for availability (social media)

## ACID vs BASE

| ACID (SQL) | BASE (NoSQL) |
|------------|--------------|
| Atomicity | Basically Available |
| Consistency | Soft state |
| Isolation | Eventual consistency |
| Durability | |

## Consistency Levels

| Level | Description | Use Case |
|-------|-------------|----------|
| Strong | Read sees latest write | Financial transactions |
| Eventual | Read may see stale data | Social media feeds |
| Causal | Respects cause-effect | Messaging systems |
| Read-your-writes | See your own writes | User profile updates |

## Strong Consistency

### How to Achieve
- Single leader with synchronous replication
- Consensus protocols (Paxos, Raft)
- Distributed transactions (2PC)

### Trade-offs
- Higher latency (wait for replication)
- Lower availability (unavailable during partitions)
- Lower throughput

## Eventual Consistency

```mermaid
sequenceDiagram
    User->>Server A: Write X=1
    Server A->>Server B: Replicate (async)
    User->>Server B: Read X
    Server B-->>User: X=0 (stale)
    Note over Server B: Eventually X=1
```

### Conflict Resolution
When concurrent writes conflict:
- **Last-write-wins (LWW)**: Timestamp decides
- **Vector clocks**: Track causality
- **CRDTs**: Conflict-free data types
- **Application logic**: Custom merge

## Consistency Patterns

### Read-Your-Writes
User always sees their own updates:
- Route reads to same replica that handled write
- Wait for replication before responding
- Include version in client, reject stale reads

### Monotonic Reads
Once you see a value, you never see older:
- Sticky sessions to same replica
- Version numbers

### Quorum Reads/Writes
```
N = total replicas
W = write quorum
R = read quorum

Strong consistency if: W + R > N
```

Example: N=3, W=2, R=2 → Strong consistency

## Two-Phase Commit (2PC)

```mermaid
sequenceDiagram
    Coordinator->>Participant A: Prepare
    Coordinator->>Participant B: Prepare
    Participant A-->>Coordinator: Ready
    Participant B-->>Coordinator: Ready
    Coordinator->>Participant A: Commit
    Coordinator->>Participant B: Commit
```

- Ensures atomic transactions across services
- Blocking: participants locked until commit/abort
- Not partition-tolerant

## Saga Pattern

Alternative to 2PC for long-running transactions:

```
T1 → T2 → T3 → Success
         ↓ (failure)
    C2 ← C3 (compensating transactions)
```

- Each step has a compensating action
- Eventually consistent
- More complex error handling

## Trade-offs

| Choice | Pros | Cons |
|--------|------|------|
| Strong consistency | Simple reasoning | Latency, availability |
| Eventual consistency | Performance, availability | Complexity, stale reads |
| 2PC | ACID across services | Blocking, not scalable |
| Saga | Scalable, non-blocking | Complex compensation logic |

## Interview Talking Points

1. **CAP awareness**: "Since we need availability, I'd choose eventual consistency with conflict resolution"
2. **Justify consistency level**: "For payments, we need strong consistency; for likes count, eventual is fine"
3. **Conflict handling**: "I'd use last-write-wins with timestamps, or CRDTs for counters"
4. **Practical solutions**: "Read-your-writes consistency is often enough for user-facing features"

## Numbers to Know

- Synchronous replication latency: 10-100ms
- Eventual consistency convergence: 100ms-few seconds
- Consensus (Raft/Paxos): 10-50ms per decision
- 2PC timeout: typically 30-60 seconds

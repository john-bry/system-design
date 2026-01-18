# Distributed Cache

Design a distributed caching system like Memcached or Redis Cluster.

## 1. Requirements

### Functional
- Key-value storage (GET, SET, DELETE)
- TTL (time-to-live) support
- Support various data types (strings, lists, hashes)
- Atomic operations (increment, CAS)
- Optional: pub/sub, transactions

### Non-Functional
- Sub-millisecond latency (<1ms)
- High throughput (100K+ ops/sec per node)
- High availability (99.99%)
- Horizontal scalability
- Data persistence (optional)

### Scale
- 10TB total cache size
- 1M operations/second
- 99.99% availability

## 2. Estimation

### Capacity
- 10TB data across cluster
- Average value size: 1KB
- Total keys: 10B keys

### Traffic
- 1M ops/second
- 80% reads, 20% writes
- **800K reads/sec, 200K writes/sec**

### Nodes
- Single node: ~100K ops/sec, 100GB RAM
- Nodes needed: 1M/100K = **10 nodes** (ops)
- Nodes for storage: 10TB/100GB = **100 nodes**
- Use 100 nodes (storage-bound)

## 3. High-Level Design

```mermaid
graph TB
    subgraph Clients
        C1[Client 1]
        C2[Client 2]
        C3[Client 3]
    end

    subgraph Cache Cluster
        subgraph Shard 1
            N1[Primary]
            R1[Replica]
        end
        subgraph Shard 2
            N2[Primary]
            R2[Replica]
        end
        subgraph Shard 3
            N3[Primary]
            R3[Replica]
        end
    end

    C1 --> N1
    C2 --> N2
    C3 --> N3
    N1 --> R1
    N2 --> R2
    N3 --> R3
```

### API Design

```
# Basic operations
GET key
SET key value [EX seconds] [PX milliseconds] [NX|XX]
DEL key [key ...]
EXISTS key [key ...]

# Atomic operations
INCR key
DECR key
SETNX key value  # Set if not exists

# TTL
EXPIRE key seconds
TTL key
PERSIST key

# Data structures
HGET hash field
HSET hash field value
LPUSH list value
RPOP list
SADD set member
```

## 4. Deep Dive

### Data Partitioning

#### Consistent Hashing

```
        Node A          Node B          Node C
           │               │               │
    ───────●───────────────●───────────────●───────
           0              120             240     360

Key "foo" → hash("foo") = 150 → Node B
Key "bar" → hash("bar") = 50  → Node A
```

Standard consistent hashing:
- Hash ring (0 to 2^32)
- Each node owns a range
- Keys map to first node clockwise

**Problem**: Uneven distribution when nodes added/removed

#### Virtual Nodes

```
Physical Nodes: A, B, C
Virtual Nodes: A1, A2, A3, B1, B2, B3, C1, C2, C3

    A1    B2    C1    A3    B1    C3    A2    C2    B3
    ─●─────●─────●─────●─────●─────●─────●─────●─────●─
```

- Each physical node has multiple virtual nodes
- Better distribution
- Smoother rebalancing

### Memory Management

#### Data Structures

```c
// Hash table entry
struct Entry {
    char* key;           // 8 bytes (pointer)
    void* value;         // 8 bytes (pointer)
    uint32_t hash;       // 4 bytes
    uint32_t expire_at;  // 4 bytes (seconds)
    struct Entry* next;  // 8 bytes (chaining)
};
// ~32 bytes overhead per key
```

#### Memory Allocation
- **Slab allocation**: Pre-allocated chunks by size class
- Reduces fragmentation
- Used by Memcached

```
Slab Classes:
64B   → small strings
256B  → medium values
1KB   → large values
4KB   → very large values
```

### Eviction Policies

| Policy | Description | Use Case |
|--------|-------------|----------|
| LRU | Least Recently Used | General purpose |
| LFU | Least Frequently Used | Long-term popularity |
| Random | Random eviction | Simple, uniform access |
| TTL | Expire oldest TTL first | Time-sensitive data |

#### Approximate LRU (Redis approach)

```python
# Sample N random keys
# Evict the one with oldest access time
def evict():
    candidates = random.sample(keys, N=5)
    oldest = min(candidates, key=lambda k: last_access[k])
    delete(oldest)
```

- Exact LRU requires tracking all access times
- Approximate is O(1) and good enough

### Replication

```mermaid
graph LR
    subgraph Shard
        Primary --> Replica1
        Primary --> Replica2
    end

    Write --> Primary
    Read --> Replica1
    Read --> Replica2
```

#### Sync vs Async Replication

| Type | Consistency | Latency | Data Loss Risk |
|------|-------------|---------|----------------|
| Sync | Strong | Higher | None |
| Async | Eventual | Lower | Possible |

**Recommendation**: Async replication with acknowledgment

```
Primary receives write
  → Replicate async to replicas
  → Acknowledge client after primary write
  → Replicas catch up (usually <10ms)
```

### Failure Handling

#### Node Failure Detection

```mermaid
sequenceDiagram
    Node A->>Node B: Heartbeat
    Node A->>Node C: Heartbeat
    Note over Node B: Node B fails
    Node A->>Node B: Heartbeat (timeout)
    Node A->>Node C: Is B alive?
    Node C->>Node A: No response from B
    Node A->>Cluster: Mark B as failed
```

- Gossip protocol for failure detection
- Majority agreement before marking failed
- Prevents false positives from network partitions

#### Failover

```mermaid
graph LR
    subgraph Before
        P1[Primary] --> R1[Replica]
    end

    subgraph After Failover
        R1_new[Replica → Primary]
    end
```

1. Detect primary failure
2. Elect replica as new primary
3. Update cluster topology
4. Clients redirect to new primary

### Client Routing

#### Option 1: Smart Client

```mermaid
graph LR
    Client --> |knows topology| N1
    Client --> N2
    Client --> N3
```

- Client maintains cluster map
- Routes directly to correct node
- Lower latency, more client complexity

#### Option 2: Proxy

```mermaid
graph LR
    Client --> Proxy
    Proxy --> N1
    Proxy --> N2
    Proxy --> N3
```

- Proxy handles routing
- Client stays simple
- Extra hop, potential bottleneck

### Cache-Aside Pattern

```mermaid
sequenceDiagram
    App->>Cache: GET key
    Cache-->>App: Miss
    App->>DB: SELECT * FROM table
    DB-->>App: Data
    App->>Cache: SET key data
    App-->>Client: Return data
```

Application manages cache:
1. Read from cache
2. On miss, read from DB
3. Write to cache
4. Return data

### Write Patterns

#### Write-Through

```
App → Cache → DB (synchronous)
```
- Consistency: Strong
- Latency: Higher

#### Write-Behind

```
App → Cache → (async) → DB
```
- Consistency: Eventual
- Latency: Lower
- Risk: Data loss if cache fails

## 5. Scaling Considerations

### Adding Nodes

1. Add new node to ring
2. Assign virtual nodes
3. Migrate data from neighbors
4. Update cluster topology
5. Clients route to new node

### Hot Keys

Problem: One key gets millions of requests

Solutions:
1. **Local caching**: Cache hot keys in application
2. **Key replication**: Replicate to all nodes
3. **Key splitting**: `hot_key_1`, `hot_key_2`, etc.

### Persistence

```mermaid
graph LR
    Write --> Memory
    Memory -->|async| AOF[Append-Only File]
    Memory -->|periodic| RDB[Snapshot]
```

- **AOF**: Log every write, replay on restart
- **RDB**: Periodic snapshots, faster recovery
- **Hybrid**: RDB for base, AOF for recent writes

## Trade-offs & Alternatives

| Decision | Choice | Alternative |
|----------|--------|-------------|
| Partitioning | Consistent hashing | Range partitioning |
| Replication | Async | Sync (stronger consistency) |
| Eviction | Approximate LRU | Exact LRU, LFU |
| Client routing | Smart client | Proxy |
| Persistence | AOF + RDB | Memory only |

## Interview Tips

1. Start with basics: "Key-value store with sub-ms latency"
2. Partitioning: "Consistent hashing with virtual nodes for even distribution"
3. Availability: "Async replication with automatic failover"
4. Eviction: "Approximate LRU - sample 5 keys, evict oldest"
5. Hot keys: "Local caching or key splitting to distribute load"

# Load Balancing

Distributing incoming traffic across multiple servers.

## Why Load Balancing?

```mermaid
graph LR
    C1[Client] --> LB[Load Balancer]
    C2[Client] --> LB
    C3[Client] --> LB
    LB --> S1[Server 1]
    LB --> S2[Server 2]
    LB --> S3[Server 3]
```

- **Scalability**: Distribute load across servers
- **Availability**: Route away from failed servers
- **Performance**: Direct to least loaded server

## L4 vs L7 Load Balancing

| Aspect | L4 (Transport) | L7 (Application) |
|--------|----------------|------------------|
| Layer | TCP/UDP | HTTP/HTTPS |
| Speed | Faster | Slower |
| Intelligence | IP + port only | URL, headers, cookies |
| Use case | Simple distribution | Content-based routing |
| Cost | Lower | Higher |

### L4 Example
Route based on IP/port only. No inspection of HTTP content.

### L7 Example
- Route `/api/*` to API servers
- Route `/static/*` to CDN
- Route by cookie for A/B testing

## Load Balancing Algorithms

| Algorithm | Description | Best For |
|-----------|-------------|----------|
| Round Robin | Rotate through servers | Equal server capacity |
| Weighted Round Robin | Rotate with weights | Different server capacities |
| Least Connections | Choose server with fewest connections | Varying request duration |
| Least Response Time | Choose fastest server | Performance-critical |
| IP Hash | Hash client IP to server | Session persistence |
| Random | Random selection | Simple, uniform load |

### Consistent Hashing
Special case for distributed caching/storage:
- Minimizes redistribution when servers added/removed
- Used by Redis Cluster, DynamoDB, Cassandra

## Health Checks

```mermaid
sequenceDiagram
    LB->>Server: Health check (every 10s)
    Server-->>LB: 200 OK
    LB->>Server: Health check
    Server-->>LB: Timeout
    LB->>LB: Mark server unhealthy
    LB->>Server: Health check (reduced frequency)
```

### Types
- **Active**: LB pings servers periodically
- **Passive**: LB observes actual traffic failures

### Health Check Endpoints
- `/health` - basic "am I alive"
- `/ready` - ready to receive traffic (dependencies connected)

## High Availability

### Active-Passive
- One active LB, one standby
- Failover on active failure
- Simpler, some downtime during failover

### Active-Active
- Multiple LBs share traffic
- DNS or anycast for distribution
- Higher availability, more complex

## Trade-offs

| Choice | Pros | Cons |
|--------|------|------|
| L4 | Fast, simple | No content awareness |
| L7 | Smart routing, SSL termination | Higher latency, cost |
| Round Robin | Simple, predictable | Ignores server load |
| Least Connections | Adapts to load | More state to track |
| Sticky sessions | Session consistency | Uneven load possible |

## Interview Talking Points

1. **Start simple**: "Round robin is fine initially; we can add sophistication as needed"
2. **L7 benefits**: "L7 lets us do SSL termination, path-based routing, and rate limiting at the edge"
3. **Session handling**: "I'd prefer stateless services over sticky sessions for better load distribution"
4. **Redundancy**: "We need at least two load balancers to avoid single point of failure"

## Numbers to Know

- HAProxy: 1M+ connections
- NGINX: 10K-100K concurrent connections
- AWS ALB: ~100K new connections/second
- Health check interval: 5-30 seconds typical
- Failover time: 10-60 seconds

# API Design

Designing interfaces for system communication.

## REST vs GraphQL vs gRPC

| Aspect | REST | GraphQL | gRPC |
|--------|------|---------|------|
| Protocol | HTTP | HTTP | HTTP/2 |
| Data format | JSON | JSON | Protobuf (binary) |
| Schema | OpenAPI (optional) | Required | Required |
| Over-fetching | Common | Solved | N/A |
| Learning curve | Low | Medium | High |
| Browser support | Native | Native | Limited |
| Use case | Public APIs | Flexible queries | Internal microservices |

## REST Best Practices

### Resource Naming
```
GET    /users              # List users
GET    /users/123          # Get user 123
POST   /users              # Create user
PUT    /users/123          # Update user 123
PATCH  /users/123          # Partial update
DELETE /users/123          # Delete user 123
GET    /users/123/orders   # User's orders
```

### HTTP Status Codes
| Code | Meaning |
|------|---------|
| 200 | OK |
| 201 | Created |
| 204 | No Content (successful delete) |
| 400 | Bad Request |
| 401 | Unauthorized |
| 403 | Forbidden |
| 404 | Not Found |
| 429 | Too Many Requests |
| 500 | Internal Server Error |

### Pagination
```
GET /users?page=2&limit=20
GET /users?cursor=abc123&limit=20  # Cursor-based (better for large datasets)
```

Response:
```json
{
  "data": [...],
  "pagination": {
    "next_cursor": "def456",
    "has_more": true
  }
}
```

### Versioning
```
/v1/users              # URL path (most common)
Accept: application/vnd.api+json;version=1  # Header
```

## Rate Limiting

```mermaid
graph LR
    C[Client] --> RL[Rate Limiter]
    RL -->|under limit| API
    RL -->|over limit| 429
```

### Algorithms

| Algorithm | Description | Pros/Cons |
|-----------|-------------|-----------|
| Token Bucket | Tokens added at fixed rate | Allows bursts |
| Leaky Bucket | Requests processed at fixed rate | Smooth output |
| Fixed Window | Count per time window | Simple, boundary spikes |
| Sliding Window | Rolling time window | Accurate, more memory |

### Response Headers
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1640000000
Retry-After: 60
```

## Authentication & Authorization

### Methods
| Method | Use Case |
|--------|----------|
| API Key | Simple, server-to-server |
| OAuth 2.0 | Third-party access |
| JWT | Stateless authentication |
| mTLS | High security, service mesh |

### JWT Structure
```
header.payload.signature
```
- Self-contained (no DB lookup)
- Expiration built-in
- Cannot be revoked (use short expiry + refresh tokens)

## Idempotency

Safe to retry without side effects.

### Idempotent Methods
- GET, PUT, DELETE: Naturally idempotent
- POST: Use idempotency key

```
POST /payments
Idempotency-Key: abc-123-unique

# Retry with same key = same result
```

## API Gateway Pattern

```mermaid
graph LR
    C[Clients] --> GW[API Gateway]
    GW --> Auth[Auth Service]
    GW --> Users[User Service]
    GW --> Orders[Order Service]
```

Responsibilities:
- Authentication/Authorization
- Rate limiting
- Request routing
- SSL termination
- Logging/monitoring
- Request/response transformation

## Trade-offs

| Choice | Pros | Cons |
|--------|------|------|
| REST | Simple, cacheable, tooling | Over-fetching, many round trips |
| GraphQL | Flexible queries, single endpoint | Complexity, caching harder |
| gRPC | Performance, streaming | Not browser-friendly |
| API Gateway | Centralized concerns | Single point of failure |

## Interview Talking Points

1. **REST default**: "I'd start with REST for its simplicity and wide adoption"
2. **GraphQL when**: "GraphQL makes sense when clients need flexible queries and we have complex, nested data"
3. **gRPC internal**: "For service-to-service communication, gRPC gives us type safety and performance"
4. **Rate limiting**: "I'd implement rate limiting at the API gateway using token bucket for flexibility"

## Numbers to Know

- REST API latency: 50-200ms typical
- gRPC latency: 10-50ms (binary, HTTP/2)
- Rate limits: 100-10K requests/minute typical
- JWT expiry: 15 min - 1 hour typical
- API Gateway overhead: 5-20ms

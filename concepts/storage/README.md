# Storage

Choosing the right storage for your data.

## Storage Types

| Type | Examples | Best For |
|------|----------|----------|
| Block | EBS, SAN | Databases, VMs |
| File | NFS, EFS | Shared files, legacy apps |
| Object | S3, GCS | Media, backups, static assets |

### Block Storage
- Low-level, raw storage blocks
- High performance, low latency
- Attached to single server
- Use: Database storage, boot volumes

### File Storage
- Hierarchical file system
- Shared access (NFS/SMB)
- Use: Shared documents, home directories

### Object Storage
- Flat namespace, key-value
- Massive scalability
- HTTP access
- Use: Images, videos, backups, data lakes

## Object Storage Deep Dive

```mermaid
graph LR
    App --> API[S3 API]
    API --> Meta[(Metadata DB)]
    API --> Storage[Distributed Storage]
```

### Key Features
- **Scalability**: Exabytes of data
- **Durability**: 99.999999999% (11 9s)
- **Availability**: 99.99%
- **Cost**: Cheap for cold data

### Access Patterns
```
PUT /bucket/key       # Upload
GET /bucket/key       # Download
DELETE /bucket/key    # Delete
HEAD /bucket/key      # Metadata only
```

### Storage Classes (AWS S3)
| Class | Use Case | Cost |
|-------|----------|------|
| Standard | Frequent access | $$$ |
| Intelligent-Tiering | Unknown pattern | $$ |
| Standard-IA | Infrequent access | $ |
| Glacier | Archive | ¢ |

## CDN (Content Delivery Network)

```mermaid
graph LR
    User --> Edge[Edge Server]
    Edge -->|cache miss| Origin[Origin Server]
    Edge -->|cache hit| User
```

### Benefits
- Reduced latency (geographically closer)
- Reduced origin load
- DDoS protection
- SSL/TLS termination

### Cache Control
```
Cache-Control: public, max-age=86400
Cache-Control: private, no-cache
Cache-Control: no-store
```

### Invalidation
- TTL expiration
- Versioned URLs: `/image.v2.png`
- Explicit purge (slow, costly)

## Database Storage Considerations

### Choosing Storage Engine
| Engine | Optimized For |
|--------|---------------|
| B-tree (InnoDB) | Read-heavy, random access |
| LSM-tree (RocksDB) | Write-heavy, sequential |
| Columnar (Parquet) | Analytics, aggregations |

### Data Modeling for Storage
- Denormalize for read performance
- Partition hot/cold data
- Archive old data to cheaper storage

## Blob Storage Patterns

### Media Upload Flow
```mermaid
sequenceDiagram
    Client->>API: Request upload URL
    API->>S3: Generate presigned URL
    S3-->>API: Presigned URL
    API-->>Client: Presigned URL
    Client->>S3: Direct upload
    S3-->>Client: Success
    Client->>API: Confirm upload
```

### Presigned URLs
- Time-limited access
- No credentials on client
- Direct upload to storage (bypass API server)

## Trade-offs

| Choice | Pros | Cons |
|--------|------|------|
| Block | Performance | Limited scalability |
| Object | Scale, cost | Higher latency |
| CDN | Global performance | Cache invalidation |
| Presigned URLs | Scalable uploads | URL management |
| Hot storage | Fast access | Expensive |
| Cold storage | Cheap | Slow retrieval |

## Interview Talking Points

1. **Object for media**: "I'd use S3 for storing images and videos - it's infinitely scalable and durable"
2. **CDN always**: "Static assets should always go through a CDN for latency and cost savings"
3. **Presigned uploads**: "Direct uploads to S3 with presigned URLs keep media traffic off our servers"
4. **Lifecycle policies**: "I'd set up lifecycle rules to move old data to Glacier after 90 days"

## Numbers to Know

- S3 latency: 50-200ms
- CDN latency: 10-50ms (edge)
- S3 throughput: 3,500 PUT/s, 5,500 GET/s per prefix
- S3 object size: 0B to 5TB
- S3 Standard: ~$0.023/GB/month
- S3 Glacier: ~$0.004/GB/month
- CDN bandwidth: ~$0.085/GB (varies by region)

# Chat System

Design a real-time chat system like WhatsApp or Slack.

## 1. Requirements

### Functional
- 1:1 messaging
- Group chats (up to 500 members)
- Online/offline status (presence)
- Message delivery status (sent, delivered, read)
- Media sharing (images, files)
- Message history and search
- Push notifications for offline users

### Non-Functional
- Real-time delivery (<100ms for online users)
- High availability
- Message ordering guaranteed
- Eventual consistency acceptable
- End-to-end encryption (optional)

### Scale
- 500M daily active users
- 50M concurrent connections
- 100B messages/day

## 2. Estimation

### Traffic
- 100B messages/day = **1.15M messages/sec**
- Average message: 100 bytes
- Peak: 5x = **5.75M messages/sec**

### Connections
- 50M concurrent = **50M WebSocket connections**
- Assuming 10K connections/server = **5,000 servers**

### Storage
- Messages: 100B × 100 bytes = **10TB/day**
- 5-year retention: **18PB**

## 3. High-Level Design

```mermaid
graph TB
    subgraph Clients
        C1[User A]
        C2[User B]
        C3[User C]
    end

    subgraph Connection Layer
        WS1[WebSocket Server 1]
        WS2[WebSocket Server 2]
    end

    subgraph Services
        Chat[Chat Service]
        Presence[Presence Service]
        Group[Group Service]
        Push[Push Service]
    end

    subgraph Storage
        MsgDB[(Message Store)]
        UserDB[(User Store)]
        Cache[(Redis)]
    end

    subgraph Queue
        Kafka[Message Queue]
    end

    C1 --> WS1
    C2 --> WS1
    C3 --> WS2
    WS1 --> Chat
    WS2 --> Chat
    Chat --> Kafka
    Kafka --> WS1
    Kafka --> WS2
    Kafka --> Push
    Chat --> MsgDB
    Presence --> Cache
```

### API Design

**WebSocket Events**:
```javascript
// Client → Server
{ "type": "message", "to": "user_456", "content": "Hello!", "client_id": "uuid" }
{ "type": "typing", "to": "user_456", "typing": true }
{ "type": "read", "message_ids": ["msg_1", "msg_2"] }

// Server → Client
{ "type": "message", "from": "user_123", "content": "Hello!", "id": "msg_789", "ts": 1234567890 }
{ "type": "delivered", "message_id": "msg_789" }
{ "type": "read", "message_id": "msg_789" }
{ "type": "presence", "user_id": "user_456", "status": "online" }
```

**REST API** (for non-real-time operations):
```
GET /messages?chat_id=xxx&before=timestamp&limit=50
GET /chats
POST /groups
POST /media/upload
```

## 4. Deep Dive

### Message Flow

```mermaid
sequenceDiagram
    participant A as User A
    participant WS1 as WebSocket Server
    participant Chat as Chat Service
    participant Kafka as Message Queue
    participant WS2 as WebSocket Server
    participant B as User B

    A->>WS1: Send message
    WS1->>Chat: Process message
    Chat->>Chat: Generate message_id
    Chat->>DB: Store message
    Chat->>Kafka: Publish message
    Chat-->>WS1: ACK (message_id)
    WS1-->>A: Sent ✓
    Kafka-->>WS2: Deliver message
    WS2-->>B: New message
    B-->>WS2: Delivered ACK
    WS2->>Kafka: Delivery status
    Kafka-->>WS1: Delivered
    WS1-->>A: Delivered ✓✓
```

### Connection Management

#### WebSocket Server Routing
How does User A find which server hosts User B?

```mermaid
graph LR
    subgraph Session Store - Redis
        R[user_456 → ws_server_2]
    end

    WS1[WS Server 1] --> R
    R --> WS2[WS Server 2]
```

- Session store maps user_id → server_id
- Updated on connect/disconnect
- Used for message routing

#### Handling Disconnections
```python
# Pseudocode
async def on_disconnect(user_id, connection_id):
    # Wait before marking offline (reconnection grace period)
    await sleep(30_seconds)
    if not user_reconnected(user_id):
        mark_offline(user_id)
        queue_pending_messages_for_push(user_id)
```

### Message Storage

#### Schema

```sql
-- Messages (sharded by chat_id)
CREATE TABLE messages (
    chat_id BIGINT,
    message_id BIGINT,  -- Snowflake ID (time-ordered)
    sender_id BIGINT,
    content TEXT,
    content_type VARCHAR(20),  -- text, image, file
    created_at TIMESTAMP,
    PRIMARY KEY (chat_id, message_id)
) WITH CLUSTERING ORDER BY (message_id DESC);

-- Chats
CREATE TABLE chats (
    chat_id BIGINT PRIMARY KEY,
    type VARCHAR(20),  -- direct, group
    participant_ids BIGINT[],
    created_at TIMESTAMP
);

-- User's chat list (for inbox)
CREATE TABLE user_chats (
    user_id BIGINT,
    chat_id BIGINT,
    last_message_id BIGINT,
    unread_count INT,
    muted BOOLEAN,
    PRIMARY KEY (user_id, last_message_id)
) WITH CLUSTERING ORDER BY (last_message_id DESC);
```

**Database choice**: Cassandra or ScyllaDB
- High write throughput
- Time-series friendly
- Easy horizontal scaling

### Presence System

```mermaid
graph LR
    subgraph Presence Service
        PS[Presence Server]
        PS --> Redis[(Redis)]
    end

    WS[WebSocket Server] -->|heartbeat| PS
    PS -->|presence update| Kafka
    Kafka --> WS
```

#### Heartbeat Protocol
```
Client sends heartbeat every 30 seconds
Server marks offline after 90 seconds of silence
```

#### Presence at Scale
- Don't broadcast to all connections
- Presence is per-chat or per-contact-list
- Fan-out on read (query presence when viewing chat)

### Group Messaging

#### Small Groups (<100 members)
- Fan-out on write: send to all members immediately
- Simple, low latency

#### Large Groups (100-500 members)
- Fan-out on read: store once, members fetch
- Reduce write amplification

```mermaid
graph LR
    Sender --> Chat[Chat Service]
    Chat --> DB[(Store once)]
    Chat --> Kafka
    Kafka --> Online[Online members]
    Kafka --> Push[Push for offline]
```

### Media Handling

```mermaid
sequenceDiagram
    Client->>API: Request upload URL
    API->>S3: Generate presigned URL
    S3-->>Client: Upload URL
    Client->>S3: Upload media
    S3-->>Client: Media URL
    Client->>WS: Send message with media_url
```

- Upload directly to S3/CDN
- Store only URL in message
- Generate thumbnails async

## 5. Scaling Considerations

### WebSocket Server Scaling
- Consistent hashing for user → server assignment
- Graceful handoff during deploys
- Connection limits per server (10K-50K)

### Message Queue Partitioning
- Partition by chat_id
- Ensures message ordering per chat
- Parallel processing across chats

### Database Sharding
- Shard by chat_id (messages stay together)
- User data: shard by user_id
- Hot chats: dedicated shards

### Multi-Region
- Each region handles its users
- Cross-region messaging via backbone
- Eventually consistent presence

## Trade-offs & Alternatives

| Decision | Choice | Alternative |
|----------|--------|-------------|
| Protocol | WebSocket | Long polling, SSE |
| Message store | Cassandra | MongoDB, DynamoDB |
| Presence | Redis pub/sub | Custom gossip protocol |
| Media | S3 + CDN | Self-hosted storage |

## Interview Tips

1. Start with scale: "50M concurrent connections is ~5K servers"
2. Real-time first: "WebSockets for online users, push for offline"
3. Message ordering: "Guaranteed per-chat via Kafka partitioning"
4. Presence carefully: "Don't fan-out globally; scope to contacts/chats"
5. Group strategy: "Fan-out on write for small groups, on read for large"

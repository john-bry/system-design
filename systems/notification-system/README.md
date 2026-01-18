# Notification System

Design a scalable notification system supporting push, email, and SMS.

## 1. Requirements

### Functional
- Send notifications via multiple channels (push, email, SMS)
- Support different notification types (transactional, marketing)
- User preferences (opt-in/out per channel)
- Delivery tracking and analytics
- Rate limiting per user
- Template management

### Non-Functional
- High throughput (millions of notifications/day)
- Reliable delivery (at-least-once)
- Low latency for transactional notifications
- Extensible (add new channels easily)

### Scale
- 100M users
- 1B notifications/day
- 3 channels (push, email, SMS)

## 2. Estimation

### Traffic
- 1B notifications/day
- Peak: 10x average = **115K notifications/sec**
- Per channel: ~40K/sec each

### Storage
- Notification record: ~500 bytes
- 30-day retention: 30B × 500B = **15TB**

## 3. High-Level Design

```mermaid
graph TB
    subgraph Producers
        Service1[Order Service]
        Service2[Auth Service]
        Service3[Marketing]
    end

    subgraph Notification System
        API[Notification API]
        Valid[Validator]
        Queue[(Message Queue)]

        subgraph Workers
            Push[Push Worker]
            Email[Email Worker]
            SMS[SMS Worker]
        end
    end

    subgraph External
        APNs[Apple APNs]
        FCM[Firebase FCM]
        SES[AWS SES]
        Twilio[Twilio]
    end

    Service1 --> API
    Service2 --> API
    Service3 --> API
    API --> Valid
    Valid --> Queue
    Queue --> Push --> APNs
    Queue --> Push --> FCM
    Queue --> Email --> SES
    Queue --> SMS --> Twilio
```

### API Design

```
POST /notifications
{
    "user_id": "12345",
    "type": "order_shipped",
    "channels": ["push", "email"],
    "data": {
        "order_id": "abc123",
        "tracking_url": "..."
    },
    "priority": "high"
}

Response: { "notification_id": "notif_xyz" }

GET /notifications/{id}/status
Response: {
    "channels": {
        "push": { "status": "delivered", "delivered_at": "..." },
        "email": { "status": "sent", "sent_at": "..." }
    }
}
```

## 4. Deep Dive

### Component Details

#### 1. Notification Service

```mermaid
graph LR
    API --> Validate[Validate Request]
    Validate --> Prefs[Check User Preferences]
    Prefs --> Template[Apply Template]
    Template --> Priority{Priority?}
    Priority -->|high| FastQ[Priority Queue]
    Priority -->|normal| NormalQ[Normal Queue]
```

Responsibilities:
- Validate request and user preferences
- Apply templates
- Route to appropriate queue
- Rate limiting

#### 2. Message Queue Architecture

```mermaid
graph LR
    subgraph Kafka Topics
        T1[push-notifications]
        T2[email-notifications]
        T3[sms-notifications]
    end

    subgraph Consumer Groups
        CG1[Push Workers x10]
        CG2[Email Workers x5]
        CG3[SMS Workers x3]
    end

    T1 --> CG1
    T2 --> CG2
    T3 --> CG3
```

- Separate topics per channel
- Consumer groups for parallel processing
- Dead letter queue for failures

#### 3. Push Notification Flow

```mermaid
sequenceDiagram
    Worker->>DB: Get device tokens for user
    DB-->>Worker: [token1, token2]
    Worker->>APNs: Send to iOS devices
    Worker->>FCM: Send to Android devices
    APNs-->>Worker: Delivery receipt
    FCM-->>Worker: Delivery receipt
    Worker->>DB: Update status
```

Considerations:
- Users have multiple devices
- Handle invalid tokens (unregister)
- Batch sends for efficiency

### Database Schema

```sql
-- Notification requests
CREATE TABLE notifications (
    id UUID PRIMARY KEY,
    user_id BIGINT NOT NULL,
    type VARCHAR(100),
    data JSONB,
    priority VARCHAR(20),
    created_at TIMESTAMP,
    INDEX idx_user_created (user_id, created_at)
);

-- Delivery status per channel
CREATE TABLE notification_deliveries (
    notification_id UUID,
    channel VARCHAR(20),
    status VARCHAR(20),  -- pending, sent, delivered, failed
    provider_id VARCHAR(100),  -- external reference
    sent_at TIMESTAMP,
    delivered_at TIMESTAMP,
    error_message TEXT,
    PRIMARY KEY (notification_id, channel)
);

-- User preferences
CREATE TABLE user_notification_preferences (
    user_id BIGINT PRIMARY KEY,
    push_enabled BOOLEAN DEFAULT true,
    email_enabled BOOLEAN DEFAULT true,
    sms_enabled BOOLEAN DEFAULT false,
    quiet_hours_start TIME,
    quiet_hours_end TIME
);

-- Device tokens
CREATE TABLE user_devices (
    user_id BIGINT,
    device_token VARCHAR(255),
    platform VARCHAR(20),  -- ios, android, web
    created_at TIMESTAMP,
    last_used_at TIMESTAMP,
    PRIMARY KEY (user_id, device_token)
);
```

### Template System

```json
{
    "template_id": "order_shipped",
    "channels": {
        "push": {
            "title": "Order Shipped!",
            "body": "Your order {{order_id}} is on the way"
        },
        "email": {
            "subject": "Your order has shipped",
            "template_file": "order_shipped.html"
        },
        "sms": {
            "body": "Order {{order_id}} shipped. Track: {{tracking_url}}"
        }
    }
}
```

### Reliability Patterns

#### At-Least-Once Delivery
```mermaid
graph LR
    Queue --> Worker
    Worker -->|success| Ack[Acknowledge]
    Worker -->|failure| Retry[Retry Queue]
    Retry -->|max retries| DLQ[Dead Letter Queue]
```

#### Idempotency
- Include notification_id in external calls
- Check if already delivered before sending
- Prevents duplicate sends on retry

#### Circuit Breaker
```python
# Pseudocode
class ProviderCircuitBreaker:
    def send(self, notification):
        if self.is_open():
            raise CircuitOpenError()
        try:
            result = self.provider.send(notification)
            self.record_success()
            return result
        except Exception as e:
            self.record_failure()
            raise
```

### Rate Limiting

#### Per-User Limits
- Max 10 push/hour (prevent spam)
- Marketing: 1/day per channel

#### Provider Limits
- APNs: Respect throttling
- Email: Warm up IPs, reputation management

## 5. Scaling Considerations

### Horizontal Scaling
- Stateless workers: scale by adding instances
- Kafka partitions: scale consumers
- Database: shard by user_id

### Priority Handling
```
High priority (transactional): < 30 seconds
Normal priority (social): < 5 minutes
Low priority (marketing): < 1 hour
```

### Multi-Region
- Deploy workers in multiple regions
- Route to user's nearest region
- Centralized analytics aggregation

## Trade-offs & Alternatives

| Decision | Choice | Alternative |
|----------|--------|-------------|
| Queue | Kafka | SQS, RabbitMQ |
| Push provider | FCM + APNs | OneSignal, Firebase only |
| Email | AWS SES | SendGrid, Mailgun |
| Storage | PostgreSQL + TimescaleDB | Cassandra |

## Interview Tips

1. Clarify channels: "Which channels? Push, email, SMS, in-app?"
2. Prioritization: "Transactional notifications need low latency"
3. Reliability: "At-least-once with idempotency keys"
4. User preferences: "Always check opt-in status before sending"
5. Provider failures: "Circuit breakers and fallback providers"

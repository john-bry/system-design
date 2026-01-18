# Message Queues

Asynchronous communication between services.

## Why Message Queues?

```mermaid
graph LR
    P[Producer] --> Q[Queue] --> C[Consumer]
```

- **Decoupling**: Services don't need to know about each other
- **Buffering**: Handle traffic spikes
- **Async processing**: Don't block on slow operations
- **Reliability**: Messages persist until processed

## Synchronous vs Asynchronous

| Aspect | Sync (HTTP/RPC) | Async (Queue) |
|--------|-----------------|---------------|
| Coupling | Tight | Loose |
| Latency | Immediate | Delayed |
| Failure handling | Cascading | Isolated |
| Throughput | Limited by slowest | Buffered |
| Complexity | Simpler | More moving parts |

## Messaging Patterns

### Point-to-Point (Queue)
```
Producer --> [Queue] --> Consumer
```
- Each message consumed by ONE consumer
- Good for: task distribution, work queues

### Publish-Subscribe (Topic)
```
Publisher --> [Topic] --> Subscriber 1
                    --> Subscriber 2
                    --> Subscriber 3
```
- Each message consumed by ALL subscribers
- Good for: events, notifications, logging

## Popular Technologies

| Technology | Type | Best For |
|------------|------|----------|
| RabbitMQ | Message broker | Complex routing, RPC |
| Apache Kafka | Event streaming | High throughput, event sourcing |
| AWS SQS | Managed queue | Simple queuing, serverless |
| Redis Pub/Sub | In-memory | Real-time, ephemeral messages |

### Kafka vs RabbitMQ

| Aspect | Kafka | RabbitMQ |
|--------|-------|----------|
| Throughput | Very high (1M+ msg/s) | High (50K msg/s) |
| Message retention | Persistent (configurable) | Until consumed |
| Ordering | Per partition | Per queue |
| Consumer model | Pull | Push/Pull |
| Use case | Event streaming, logs | Task queues, RPC |

## Delivery Guarantees

| Guarantee | Description | Trade-off |
|-----------|-------------|-----------|
| At-most-once | May lose messages | Fastest |
| At-least-once | May duplicate messages | Requires idempotency |
| Exactly-once | No loss, no duplicates | Slowest, complex |

### Achieving Exactly-Once
- Idempotent consumers (handle duplicates)
- Transactional outbox pattern
- Kafka transactions

## Message Ordering

### Strategies
1. **Single partition/queue**: Total order, limited throughput
2. **Partition by key**: Order within key (e.g., per user)
3. **Sequence numbers**: Consumer reorders

## Dead Letter Queue (DLQ)

```mermaid
graph LR
    P[Producer] --> Q[Main Queue]
    Q --> C[Consumer]
    C -->|failure| DLQ[Dead Letter Queue]
    DLQ --> Alert[Alert/Manual Review]
```

Messages that fail processing after retries go to DLQ for investigation.

## Trade-offs

| Choice | Pros | Cons |
|--------|------|------|
| Sync | Simple, immediate | Tight coupling |
| Async | Resilient, scalable | Complexity, eventual consistency |
| At-least-once | No data loss | Must handle duplicates |
| Exactly-once | Clean semantics | Performance overhead |

## Interview Talking Points

1. **Why async**: "I'd use a queue here to decouple services and handle traffic spikes"
2. **Technology choice**: "Kafka for event streaming, SQS for simple task queues"
3. **Idempotency**: "With at-least-once delivery, I'd make consumers idempotent using a processed message ID table"
4. **Failure handling**: "Failed messages go to a DLQ; we can alert and replay them after fixing the issue"

## Numbers to Know

- Kafka: 1M+ messages/second per broker
- SQS: ~3K messages/second (standard), 30K (FIFO)
- RabbitMQ: ~50K messages/second
- Message latency: 1-100ms typical
- Retention: Kafka days-weeks, SQS 4-14 days

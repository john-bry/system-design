# System Designs

Complete system design case studies. Practice these to prepare for interviews.

## Systems

| System | Key Concepts | Difficulty |
|--------|--------------|------------|
| [URL Shortener](url-shortener/) | Hashing, key generation, redirection | Easy |
| [Rate Limiter](rate-limiter/) | Token bucket, distributed counting | Easy |
| [Notification System](notification-system/) | Message queues, push/pull, fanout | Medium |
| [Chat System](chat-system/) | WebSockets, presence, message storage | Medium |
| [News Feed](news-feed/) | Fan-out, ranking, caching | Hard |
| [Distributed Cache](distributed-cache/) | Consistent hashing, replication | Hard |

## How to Study

1. **Don't memorize** - Understand the WHY behind each decision
2. **Draw from scratch** - Practice whiteboard diagrams
3. **Talk through it** - Explain designs out loud
4. **Explore alternatives** - Know trade-offs of different approaches

## Interview Template

For each system, follow this structure:

```
1. Requirements (5 min)
   └── Functional: What does it DO?
   └── Non-functional: Scale, latency, availability?

2. Estimation (5 min)
   └── Users, QPS, storage, bandwidth

3. High-Level Design (15 min)
   └── Core components
   └── Data flow
   └── API design

4. Deep Dive (15 min)
   └── Database schema
   └── Scaling strategies
   └── Edge cases
```

## Adding New Systems

1. Create folder: `systems/new-system/`
2. Add `README.md` following the structure above
3. Include Mermaid diagrams for architecture
4. Update this index

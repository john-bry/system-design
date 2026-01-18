# System Design Study Guide

A comprehensive repository for learning system design concepts and preparing for technical interviews.

## Quick Start

1. **New to system design?** Start with [concepts/](concepts/) to build foundational knowledge
2. **Prepping for interviews?** Review [templates/](templates/) for the interview framework
3. **Want to practice?** Work through designs in [systems/](systems/)

## Contents

### [Concepts](concepts/)
Foundational building blocks of distributed systems:
- [Scaling](concepts/scaling/) - Horizontal vs vertical, stateless design
- [Databases](concepts/databases/) - SQL vs NoSQL, sharding, replication
- [Caching](concepts/caching/) - Strategies, Redis, CDN
- [Load Balancing](concepts/load-balancing/) - Algorithms, L4 vs L7
- [Message Queues](concepts/message-queues/) - Kafka, async patterns
- [Consistency Patterns](concepts/consistency-patterns/) - CAP, ACID, eventual consistency
- [API Design](concepts/api-design/) - REST, GraphQL, gRPC
- [Storage](concepts/storage/) - Blob storage, file systems

### [Systems](systems/)
Complete system design case studies:
- [URL Shortener](systems/url-shortener/) - TinyURL/bit.ly
- [Rate Limiter](systems/rate-limiter/) - API throttling
- [Notification System](systems/notification-system/) - Push/email/SMS
- [Chat System](systems/chat-system/) - WhatsApp/Slack
- [News Feed](systems/news-feed/) - Twitter/Facebook timeline
- [Distributed Cache](systems/distributed-cache/) - Redis cluster

### [Templates](templates/)
Interview frameworks and checklists:
- [Interview Template](templates/interview-template.md) - 4-step approach
- [Requirements Checklist](templates/requirements-checklist.md) - Questions to ask
- [Estimation Cheatsheet](templates/estimation-cheatsheet.md) - Numbers to know

### [Code Snippets](code-snippets/)
Reference implementations in Python:
- [Consistent Hashing](code-snippets/consistent-hashing.py)
- [Rate Limiter](code-snippets/rate-limiter.py)
- [LRU Cache](code-snippets/lru-cache.py)

## Interview Framework (TL;DR)

```
1. REQUIREMENTS (5 min)
   - Clarify functional requirements
   - Define non-functional requirements (scale, latency, availability)

2. ESTIMATION (5 min)
   - Users, QPS, storage, bandwidth

3. HIGH-LEVEL DESIGN (15 min)
   - Core components and data flow
   - API design
   - Database schema

4. DEEP DIVE (15 min)
   - Scaling bottlenecks
   - Trade-offs and alternatives
```

## Resources

- [Designing Data-Intensive Applications](https://dataintensive.net/) - Martin Kleppmann
- [System Design Primer](https://github.com/donnemartin/system-design-primer) - GitHub
- [ByteByteGo](https://bytebytego.com/) - Alex Xu

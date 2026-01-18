# Requirements Checklist

Questions to ask during the requirements phase of a system design interview.

---

## Functional Requirements

### Users & Access
- [ ] Who are the users? (consumers, businesses, internal)
- [ ] How many users? (scale indicator)
- [ ] Authentication required?
- [ ] Different user roles/permissions?

### Core Features
- [ ] What are the must-have features?
- [ ] What's explicitly out of scope?
- [ ] Any mobile-specific requirements?
- [ ] API access for third parties?

### Data
- [ ] What data do we need to store?
- [ ] How long to retain data?
- [ ] Any compliance requirements? (GDPR, HIPAA)
- [ ] Can data be deleted?

### Operations
- [ ] Read-heavy or write-heavy?
- [ ] Real-time or batch processing?
- [ ] Any time-sensitive operations?

---

## Non-Functional Requirements

### Scale

| Question | Why It Matters |
|----------|----------------|
| Daily/monthly active users? | Traffic estimation |
| Requests per second? | Server capacity |
| Data size per user? | Storage planning |
| Growth rate? | Future scaling |

### Performance

| Question | Typical Targets |
|----------|-----------------|
| Read latency? | <100ms user-facing |
| Write latency? | <500ms acceptable |
| Throughput? | Depends on use case |
| Page load time? | <3s for web |

### Availability & Reliability

| Question | Typical Targets |
|----------|-----------------|
| Uptime requirement? | 99.9% (8h downtime/year) |
| | 99.99% (52min/year) |
| Disaster recovery? | RPO, RTO requirements |
| Data durability? | 99.999999999% (S3 standard) |

### Consistency

| Question | Options |
|----------|---------|
| Strong consistency needed? | Banking, inventory |
| Eventual consistency OK? | Social media, analytics |
| Read-your-writes needed? | User profiles |

### Geographic

- [ ] Global or single region?
- [ ] Data residency requirements?
- [ ] Latency for international users?

---

## Clarifying Questions by System Type

### Social/Feed Systems
- Chronological or ranked feed?
- Real-time updates needed?
- Celebrity/influencer scale (fan-out)?
- Content types (text, images, video)?

### Messaging/Chat
- 1:1 only or groups?
- Max group size?
- Message persistence?
- End-to-end encryption?
- Offline message delivery?

### E-commerce
- Inventory consistency model?
- Payment processing in scope?
- Order status tracking?
- Peak traffic (Black Friday)?

### Search Systems
- Full-text or structured queries?
- Fuzzy matching needed?
- Auto-complete/suggestions?
- Result ranking criteria?

### Storage Systems
- File sizes (small/large)?
- Access patterns (hot/cold)?
- Sharing/permissions?
- Versioning needed?

### Real-time Systems
- Latency tolerance?
- Message ordering guarantees?
- At-least-once or exactly-once?
- Pub/sub or point-to-point?

---

## Red Flags (Requirements to Push Back On)

⚠️ "100% availability" → Impossible, clarify to 99.99%
⚠️ "Zero latency" → Clarify acceptable bounds
⚠️ "Infinite scale" → Get concrete numbers
⚠️ "Strong consistency everywhere" → Expensive, usually not needed
⚠️ "All features on day 1" → Prioritize MVP

---

## Template for Summarizing Requirements

```markdown
## Requirements Summary

### Functional
1. [Core feature 1]
2. [Core feature 2]
3. [Core feature 3]

### Non-Functional
- **Scale**: X DAU, Y requests/sec
- **Latency**: <Z ms for critical paths
- **Availability**: 99.X%
- **Consistency**: [Strong/Eventual] for [reason]

### Out of Scope
- [Feature explicitly excluded]
- [Feature explicitly excluded]

### Assumptions
- [Assumption 1]
- [Assumption 2]
```

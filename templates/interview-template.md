# System Design Interview Template

Use this framework for any system design question. Spend ~45 minutes total.

---

## Step 1: Requirements Clarification (5 minutes)

### Questions to Ask

**Functional Requirements** (What does it do?)
- [ ] What are the core features?
- [ ] Who are the users?
- [ ] What are the main use cases?
- [ ] What's in scope vs out of scope?

**Non-Functional Requirements** (How well does it do it?)
- [ ] What's the expected scale? (users, requests, data)
- [ ] What are the latency requirements?
- [ ] What's the availability target? (99.9%? 99.99%?)
- [ ] Is consistency or availability more important?
- [ ] Any geographic requirements?

### Template Response

> "Let me make sure I understand the requirements..."
>
> **Functional**: The system should [core features]
>
> **Non-Functional**:
> - Scale: X users, Y requests/second
> - Latency: <Z ms for [critical operation]
> - Availability: 99.X%

---

## Step 2: Capacity Estimation (5 minutes)

### Key Calculations

```
Traffic:
- Daily active users (DAU): ___
- Requests per user per day: ___
- Total requests/day: DAU × requests/user = ___
- Requests/second: total / 86,400 = ___
- Peak: average × 10 = ___

Storage:
- Data per record: ___ bytes
- Records per day: ___
- Daily storage: ___
- Yearly storage: daily × 365 = ___
- 5-year storage: ___

Bandwidth:
- Request size: ___ KB
- Response size: ___ KB
- Bandwidth: requests/sec × size = ___ MB/s
```

### Template Response

> "Let me do some quick math on scale..."
>
> - Traffic: X requests/second (Y at peak)
> - Storage: Z TB over 5 years
> - Bandwidth: W MB/s

---

## Step 3: High-Level Design (15 minutes)

### Draw the Architecture

```
[Client] → [Load Balancer] → [API Servers] → [Database]
                                  ↓
                              [Cache]
```

### Cover These Components

1. **Client layer**: Web, mobile, API consumers
2. **API layer**: REST/GraphQL/gRPC endpoints
3. **Service layer**: Business logic
4. **Data layer**: Database, cache, storage
5. **Supporting**: Message queues, CDN, etc.

### Define APIs

```
POST /resource
GET /resource/{id}
PUT /resource/{id}
DELETE /resource/{id}
```

### Database Schema

```sql
CREATE TABLE main_entity (
    id BIGINT PRIMARY KEY,
    field1 VARCHAR(255),
    field2 INT,
    created_at TIMESTAMP
);
```

### Template Response

> "Here's my high-level design..."
>
> [Draw diagram]
>
> "The flow is: [explain data flow]"
>
> "For the API, I'd have: [list endpoints]"
>
> "For storage, I'm thinking: [database choice + why]"

---

## Step 4: Deep Dive (15 minutes)

### Pick 2-3 Areas to Explore

Typical deep dives:
- [ ] Database design & scaling
- [ ] Caching strategy
- [ ] Message queue usage
- [ ] API rate limiting
- [ ] Search functionality
- [ ] Real-time features
- [ ] Data partitioning
- [ ] Consistency model

### For Each Deep Dive

1. **Problem**: What challenge are we solving?
2. **Options**: What are the alternatives?
3. **Decision**: What do we choose and why?
4. **Trade-offs**: What are we giving up?

### Template Response

> "Let me dive deeper into [component]..."
>
> "The challenge here is [problem]"
>
> "We could do [option A] or [option B]"
>
> "I'd recommend [choice] because [reason]"
>
> "The trade-off is [what we sacrifice]"

---

## Step 5: Wrap-Up (5 minutes)

### Address These

- [ ] Single points of failure
- [ ] Monitoring & alerting
- [ ] Future scalability
- [ ] Security considerations

### Template Response

> "To summarize, the system handles [requirements] by [key design decisions]"
>
> "For reliability, we have [redundancy measures]"
>
> "If we need to scale further, we could [future improvements]"

---

## Anti-Patterns to Avoid

❌ Jumping straight to solution without clarifying requirements
❌ Over-engineering from the start
❌ Ignoring trade-offs
❌ Not doing back-of-envelope math
❌ Focusing only on happy path
❌ Silent thinking (talk through your process!)

## Pro Tips

✅ Think out loud - interviewers want to see your thought process
✅ Draw diagrams - visual communication is powerful
✅ Ask clarifying questions - shows thoroughness
✅ Discuss trade-offs - shows maturity
✅ Start simple, then scale - iterative design
✅ Use concrete numbers - grounds the discussion

# News Feed

Design a social media news feed like Twitter or Facebook timeline.

## 1. Requirements

### Functional
- Users can post content (text, images, videos)
- Users see feed of posts from people they follow
- Feed is personalized and ranked
- Support likes, comments, shares
- Real-time updates for new posts

### Non-Functional
- Feed generation < 500ms
- Support 500M daily active users
- High availability
- Eventually consistent (slight delay acceptable)

### Scale
- 500M DAU
- Average user follows 200 people
- Average user posts 2x/week
- 10 feed refreshes/day per user

## 2. Estimation

### Traffic
- Feed reads: 500M × 10 = **5B/day** = **60K/sec**
- Posts: 500M × 2/7 = **140M/day** = **1.6K/sec**
- Peak: 10x = **600K reads/sec**

### Storage
- Post: ~1KB (text + metadata)
- 140M posts/day × 1KB = **140GB/day**
- 5 years: **250TB**

### Fan-out
- Average 200 followers
- 140M posts × 200 = **28B fan-out operations/day**

## 3. High-Level Design

```mermaid
graph TB
    subgraph Write Path
        U1[User Posts] --> PostService[Post Service]
        PostService --> PostDB[(Post Store)]
        PostService --> Fanout[Fan-out Service]
        Fanout --> FeedCache[(Feed Cache)]
        Fanout --> Notify[Notification]
    end

    subgraph Read Path
        U2[User Reads Feed] --> FeedService[Feed Service]
        FeedService --> FeedCache
        FeedService --> Ranker[Ranking Service]
        Ranker --> U2
    end
```

### API Design

```
POST /posts
{
    "content": "Hello world!",
    "media_urls": ["..."],
    "visibility": "public"
}

GET /feed?cursor=xxx&limit=20
Response: {
    "posts": [...],
    "next_cursor": "yyy"
}

GET /users/{id}/posts?cursor=xxx
POST /posts/{id}/like
POST /posts/{id}/comment
```

## 4. Deep Dive

### Feed Generation Strategies

#### Push Model (Fan-out on Write)

```mermaid
graph LR
    Post[New Post] --> Fanout[Fan-out Service]
    Fanout --> F1[Follower 1's Feed]
    Fanout --> F2[Follower 2's Feed]
    Fanout --> FN[Follower N's Feed]
```

**How it works**:
1. User posts content
2. Fan-out service gets list of followers
3. Push post to each follower's feed cache

**Pros**:
- Fast feed reads (pre-computed)
- Simple read path

**Cons**:
- High write amplification (celebrity problem)
- Wasted work for inactive users

#### Pull Model (Fan-out on Read)

```mermaid
graph LR
    Read[Read Feed] --> Fetch[Fetch Service]
    Fetch --> P1[User 1's Posts]
    Fetch --> P2[User 2's Posts]
    Fetch --> PN[User N's Posts]
    Fetch --> Merge[Merge & Rank]
```

**How it works**:
1. User requests feed
2. Fetch recent posts from all followees
3. Merge and rank in real-time

**Pros**:
- No write amplification
- Fresh data

**Cons**:
- Slow reads (many queries)
- High compute at read time

#### Hybrid Approach (Recommended)

```mermaid
graph TB
    Post[New Post] --> Check{Celebrity?}
    Check -->|No| Push[Push to follower feeds]
    Check -->|Yes| Skip[Skip fan-out]

    Read[Read Feed] --> Cache[Get cached feed]
    Cache --> Merge[Merge celebrity posts]
    Merge --> Rank[Rank & return]
```

- **Push** for regular users (most users)
- **Pull** for celebrities (>10K followers)
- Merge at read time

### Feed Cache Structure

```
Key: feed:{user_id}
Value: List of (post_id, score, timestamp)
Structure: Sorted set in Redis

ZADD feed:123 timestamp post_id
ZREVRANGE feed:123 0 19  # Get top 20
```

Considerations:
- Keep only last ~1000 posts per user
- TTL for old entries
- Fallback to database if cache miss

### Post Storage

```sql
-- Posts table
CREATE TABLE posts (
    id BIGINT PRIMARY KEY,  -- Snowflake ID
    user_id BIGINT NOT NULL,
    content TEXT,
    media_urls JSONB,
    visibility VARCHAR(20),
    like_count INT DEFAULT 0,
    comment_count INT DEFAULT 0,
    created_at TIMESTAMP,
    INDEX idx_user_created (user_id, created_at DESC)
);

-- Social graph
CREATE TABLE follows (
    follower_id BIGINT,
    followee_id BIGINT,
    created_at TIMESTAMP,
    PRIMARY KEY (follower_id, followee_id)
);

CREATE INDEX idx_followers ON follows(followee_id);
```

### Ranking Algorithm

```python
def calculate_score(post, user):
    # Base score from engagement
    engagement = (
        post.likes * 1.0 +
        post.comments * 2.0 +
        post.shares * 3.0
    )

    # Time decay (newer = higher)
    age_hours = (now - post.created_at).hours
    time_decay = 1 / (1 + age_hours / 24)

    # Affinity (how close is poster to viewer)
    affinity = get_affinity(user, post.author)

    # Content type boost
    type_boost = 1.2 if post.has_media else 1.0

    return engagement * time_decay * affinity * type_boost
```

Ranking factors:
- **Recency**: Newer posts score higher
- **Engagement**: Likes, comments, shares
- **Affinity**: User's relationship with author
- **Content type**: Videos may rank higher
- **Diversity**: Avoid showing all posts from one user

### Real-time Updates

```mermaid
graph LR
    Post[New Post] --> Kafka
    Kafka --> WS[WebSocket Service]
    WS --> Online[Online followers]
```

Options:
1. **WebSocket push**: Instant but resource-intensive
2. **Polling**: Simple, slight delay
3. **Long polling**: Balance of both

Recommendation: WebSocket for active tab, polling otherwise

### Celebrity Problem

Users with millions of followers:
- Fan-out would create billions of writes
- Solution: Hybrid approach

```
IF follower_count > 10,000:
    skip_fanout = True
    # Fetch celebrity posts at read time
ELSE:
    fan_out_to_followers()
```

## 5. Scaling Considerations

### Sharding Strategy

| Data | Shard Key | Reason |
|------|-----------|--------|
| Posts | user_id | User's posts together |
| Feed cache | user_id | User's feed together |
| Social graph | follower_id | Get followees fast |

### Caching Layers

```
Client Cache (app)
    ↓
CDN (static media)
    ↓
Feed Cache (Redis)
    ↓
Post Cache (Redis)
    ↓
Database
```

### Geographic Distribution

- Feed cache per region
- Posts replicated globally
- Fan-out happens in author's region
- Cross-region sync for followers

## Trade-offs & Alternatives

| Decision | Choice | Alternative |
|----------|--------|-------------|
| Fan-out | Hybrid | Pure push or pull |
| Feed cache | Redis sorted sets | Cassandra |
| Ranking | ML model | Simple heuristics |
| Real-time | WebSocket | Polling |
| Post store | PostgreSQL + sharding | Cassandra |

## Interview Tips

1. Clarify ranking: "Chronological or ranked? Instagram vs Twitter style?"
2. Address celebrities: "Hybrid approach - push for most, pull for celebrities"
3. Explain trade-offs: "Push gives fast reads but expensive writes"
4. Ranking depth: "Score = f(recency, engagement, affinity)"
5. Cache strategy: "Feed cache in Redis, invalidate on unfollow"

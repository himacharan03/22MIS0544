# Stage 1

## Core Actions
1. Fetch notifications for a logged-in user.
2. Mark a notification as read.
3. Mark all notifications as read.
4. Get unread notification count.
5. Create a new notification (admin/system use).

## REST API Endpoints

### 1. Fetch Notifications
**Endpoint:** `GET /api/v1/notifications`
**Headers:** 
```json
{
  "Authorization": "Bearer <token>"
}
```
**Response (200 OK):**
```json
{
  "notifications": [
    {
      "id": "uuid",
      "type": "Placement | Result | Event",
      "message": "Notification content",
      "timestamp": "2026-04-22 17:51:30",
      "isRead": false
    }
  ],
  "pagination": { "nextCursor": "abc" }
}
```

### 2. Mark Notification as Read
**Endpoint:** `PATCH /api/v1/notifications/{id}/read`
**Headers:** `Authorization: Bearer <token>`
**Response (200 OK):** `{"status": "success"}`

### 3. Mark All as Read
**Endpoint:** `POST /api/v1/notifications/read-all`
**Headers:** `Authorization: Bearer <token>`
**Response (200 OK):** `{"status": "success"}`

### 4. Get Unread Count
**Endpoint:** `GET /api/v1/notifications/unread-count`
**Headers:** `Authorization: Bearer <token>`
**Response (200 OK):** `{"count": 5}`

## Real-Time Notifications Mechanism
Use WebSockets (or Server-Sent Events / SSE) for real-time delivery. When a user connects to the platform, a socket connection is established. A Redis Pub/Sub mechanism backs the application server to broadcast events to the respective open socket connections.

---

# Stage 2

## Storage Choice
**Suggested DB:** NoSQL Document Store (e.g., MongoDB) or highly scalable relational DB like PostgreSQL with horizontal scaling. Given notifications are read-heavy, often structureless or evolving schema, and require TTL (time-to-live), MongoDB or Cassandra works well.

## DB Schema (JSON representation)
```json
{
  "_id": "d146095a...",
  "studentId": "1042",
  "type": "Result",
  "message": "mid-sem",
  "timestamp": ISODate("2026-04-22T17:51:30Z"),
  "isRead": false,
  "createdAt": ISODate(...)
}
```

## Potential Problems with Volume
- Storage cost explosion.
- Query performance drops (tables scans).

## Solutions
- Data Archiving and TTL. Delete or move notifications older than 30 days to cold storage.
- Database Sharding by `studentId` so queries scale horizontally.

## Queries
Fetch unread:
`db.notifications.find({ studentId: "1042", isRead: false }).sort({ createdAt: -1 })`

---

# Stage 3

**Current Query:**
```sql
SELECT * FROM notifications 
WHERE studentID = 1042 AND isRead = false 
ORDER BY createdAt DESC;
```

**Why is it slow?**
It is performing a full table scan or the existing indexes aren't selective enough for 5M rows.

**What to change & Computation Cost:**
Add a composite index: `CREATE INDEX idx_student_read_created ON notifications (studentID, isRead, createdAt DESC);`
Computation cost drops from O(n) to O(log n).

**Is indexing every column effective?**
No. It slows down insert/update/delete operations and takes up large amounts of memory. Indexes should be tailored to actual query patterns.

**Query (Placement in last 7 days):**
```sql
SELECT DISTINCT studentID FROM notifications
WHERE notificationType = 'Placement' 
  AND createdAt >= NOW() - INTERVAL '7 days';
```

---

# Stage 4

**Problem:** Fetching on each page load crushes the DB.

**Solutions & Trade-offs:**
1. **Caching (Redis/Memcached)**
   - Cache unread counts or recent notifications per user.
   - *Trade-off:* Stale data potential if cache invalidation fails. Adds infrastructure complexity.
2. **WebSocket / Real-Time Push**
   - Push state instead of polling on load.
   - *Trade-off:* Managing millions of persistent websocket connections requires high memory and robust load-balancers.
3. **Local Storage/IndexedDB on Client**
   - Store notifications on the device and sync only changes (deltas).
   - *Trade-off:* Client-side logic gets complex; harder to ensure sync across devices.

*Recommendation:* Use API caching for normal page loads paired with WebSockets for instant updates.

---

# Stage 5

**Observed Shortcomings in Pseudocode:**
- Synchronous serial execution: `send_email` blocks `save_to_db` and real-time push. 
- A failure midway breaks the loop, starving remaining students.
- High Latency.

**Redesign for Reliability and Speed:**
Event-driven Architecture & Message Queuing (RabbitMQ / Kafka / BullMQ).

**Should DB and Email happen together?**
No. Separating concerns using async background workers avoids HTTP timeouts. 

**Revised Pseudocode:**
```python
function notify_all(student_ids: array, message: string):
    # Step 1: Bulk insert into DB to guarantee data is stored
    batch_save_to_db(student_ids, message)
    
    # Step 2: Push events to a distributed message queue for async processing
    event_queue.push(topic="send_emails", payload={student_ids, message})
    event_queue.push(topic="realtime_push", payload={student_ids, message})

# Background Consumer 1 (Workers scale horizontally)
function process_emails(job):
    for id in job.student_ids:
        try:
            send_email(id, job.message)
        except Exception:
            retry_queue.push(id, job.message) # Handled gracefully

# Background Consumer 2
function process_realtime(job):
    batch_push_to_sockets(job.student_ids, job.message)
```

---

# Stage 6

## Managing Top 10 Efficiently
To efficiently maintain the top 10 notifications per user as new ones stream in, you can utilize an in-memory datastore like Redis using Sorted Sets (`ZSET`).
When a notification is generated, a score is calculated. For Redis, you could create a composite score based on the priority value and the Unix timestamp:
`Score = (PriorityWeight * BIG_CONSTANT) + Timestamp`

* `Placement` = 3
* `Result` = 2
* `Event` = 1
This allows fetching top 10 in O(log N).

Since the task requested code that calculates this from a fetched array without DB query, see `priority_notifications.py` for implementation.

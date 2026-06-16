# Redis Streams: Pros and Cons

## Pros

- **Persistence** — Messages are stored on disk and survive consumer restarts, unlike Pub/Sub which is fire-and-forget.
- **Consumer groups** — Multiple consumers can share a stream, each receiving a unique subset of messages, enabling horizontal scaling.
- **At-least-once delivery** — Messages are acknowledged explicitly (`XACK`), so unprocessed messages can be reclaimed and retried.
- **Backlog replay** — New consumers can read from any point in the stream, including the beginning, making it easy to replay history.
- **Low latency** — Built on Redis's in-memory engine; produces and consumes messages in sub-millisecond time under normal load.
- **Built-in ordering** — Messages have monotonically increasing IDs and are always delivered in insertion order.
- **Pending entry tracking** — Redis tracks which messages were delivered but not yet acknowledged, making failure recovery straightforward.

## Cons

- **Memory pressure** — Streams grow indefinitely unless you set `MAXLEN` or manually trim with `XTRIM`; large streams eat RAM.
- **No true fan-out** — Consumer groups split messages; if you need every consumer to see every message (broadcast), Pub/Sub or multiple streams are a better fit.
- **No dead-letter queue** — Redis has no built-in DLQ; failed messages must be manually identified via `XPENDING` and handled in application code.
- **Operational complexity** — Consumer group management (creating groups, claiming stale pending messages with `XCLAIM`) adds code and operational overhead compared to simpler queues.
- **Single-node bottleneck** — A single stream lives on one Redis node; sharding requires multiple streams managed at the application layer.
- **Limited query capability** — You can seek by ID or range, but there is no filtering, aggregation, or secondary indexing — it is a log, not a database.
- **Persistence trade-offs** — Durability depends on Redis persistence config (RDB/AOF); with default settings, a crash can still lose recent messages.

## Redis Queues vs. Streams vs. Pub/Sub

| | Queues (RQ / List-based) | Streams | Pub/Sub |
|---|---|---|---|
| **Persistence** | Yes (Redis List) | Yes (append-only log) | No (fire-and-forget) |
| **Message retention** | Consumed and gone | Retained until trimmed | Never stored |
| **Delivery model** | One consumer per message | One consumer per message (group) or all (replay) | All active subscribers |
| **Replay history** | No | Yes — read from any offset | No |
| **At-least-once delivery** | Yes (with ACK logic) | Yes (`XACK` + pending entries) | No |
| **Consumer scaling** | Multiple workers compete | Consumer groups share load | All subscribers get all messages |
| **Complexity** | Low | Medium | Low |

### When to use each

**Queues** — Task/job dispatch where each job should be processed exactly once by one worker. RQ and Celery sit on top of this model. Best when you just need background workers and don't care about message history.

**Streams** — Event pipelines where you need durability, ordering, replay, and the ability to scale consumers independently. Good for audit logs, event sourcing, or feeding multiple downstream systems from one source.

**Pub/Sub** — Real-time broadcast where it's acceptable to drop messages (e.g. live notifications, cache invalidation signals). Simple and fast, but any subscriber that is offline misses messages permanently.

# Jobs and side effects

**Apply:** writing a job, consumer, scheduled task or event, calling another service after a database write, or comparing and storing times.  
**Skip:** all the work fits in one database transaction and uses no clock.  
**See also:** data-concurrency (locking), resilience (retries, shutdown), integrations-webhooks (inbound events).

## Rules

- **JOB-01** — Do not treat a database write and a publish or API call as one atomic step. (§12.1)
- **JOB-02** — Use an outbox when a database write must also publish an event. *Skip if:* losing the event is acceptable, and a comment says why. (§12.2)
- **JOB-03** — Give each step of a cross-service workflow a compensating action. (§12.3)
- **JOB-04** — Version event schemas and evolve them compatibly. (§12.4)
- **JOB-05** — Do not assume message order; detect stale and missing events. (§12.5)
- **JOB-06** — Make every job safe to run twice, using a unique constraint rather than an application check. (§13)
- **JOB-07** — Store time in UTC with timezone-aware types. Never trust client time for security. (§14)

## Chapter 12: Reliable Side Effects — Transactions, Outbox, and Sagas

A frequent and subtle agent error: committing a database change and publishing an event (or calling another service) as if both always succeed together. They do not. The process can crash between them, leaving the database updated but the event never sent — or the event sent but the database rolled back.

### 12.1 The dual-write problem

```python
# WRONG — if the process dies after commit, the event is lost forever;
# if publish() throws after commit, the DB and the world disagree
with db.begin():
    order.status = "paid"
db.commit()
event_bus.publish(OrderPaid(order.id))   # not part of the transaction
```

### 12.2 The transactional outbox pattern

Write the event into the same database, in the same transaction, as the state change. A separate relay reads the outbox and publishes. Now the state change and the *intent to publish* commit atomically.

```python
# RIGHT — state and event commit together
with db.begin():
    order.status = "paid"
    db.add(OutboxEvent(type="OrderPaid", payload={"order_id": order.id}))
# A background relay reads unpublished OutboxEvents, publishes them,
# and marks them sent — retrying safely because consumers are idempotent.
```

### 12.3 Sagas and compensation for cross-service workflows

When a workflow spans services and cannot share one transaction (reserve inventory, charge card, schedule shipping), the agent models it as a sequence of steps each with a compensating action, so a failure midway can be unwound deliberately rather than left half-done. The agent should not pretend a distributed multi-step operation is atomic when it is not.

**Common mistake:** the agent treats "save to DB" and "publish event"/"call API" as one logical unit with no mechanism to keep them consistent. Under normal conditions it works; under a crash or a downstream timeout it produces ghost orders, double sends, or lost events.

### 12.4 Version event schemas

A published event is a contract, like an API (Chapter 15), and old events may sit in a queue or be replayed long after the code that wrote them has changed.

- Give each event an id, a type, a schema version, and the time it occurred.
- Add optional fields freely. Never change the meaning or type of an existing field, or remove one a consumer uses.
- For a breaking change, publish a new version beside the old one until consumers have moved.
- Consumers ignore fields they do not know and reject versions they cannot process, loudly, to a dead-letter queue.

### 12.5 Do not assume ordering

Most brokers guarantee order only within a partition or group, and retries can reorder messages even there. Partition by the entity whose order matters, and carry a sequence number or version so a consumer can detect a stale or missing event instead of overwriting newer state with older state.

## Chapter 13: Make Background Jobs Idempotent

Queues retry. Workers crash mid-task. Cron jobs overlap. Messages arrive twice. A background job must assume it will run more than once on the same input, and ensure that repeated execution does not corrupt state.

A reliable job handles: duplicate delivery, partial completion, retry after failure, dependency timeout, cancellation, poison messages, rate limits, ordering assumptions, and dead-letter queues — and emits logs and metrics.

### 13.1 The idempotency key pattern

```python
# RIGHT — a unique key makes "process this payment" safe to deliver twice
def handle_payment_event(event):
    with db.begin():
        inserted = db.execute(
            "INSERT INTO processed_events (id) VALUES (:id) ON CONFLICT (id) DO NOTHING",
            {"id": event.id},
        ).rowcount
        if inserted == 0:
            log.info("event already processed; skipping", event_id=event.id)
            return   # second delivery is a no-op, not a double charge
        apply_payment(event)   # database writes only, in this same transaction
    # If apply_payment fails, for any reason, the marker rolls back with it and the
    # error propagates, so the event is retried instead of being marked as done.
```

The unique constraint, not the application logic, is what guarantees once-only effect — because the constraint holds even if two deliveries run concurrently.

Do not wrap the whole block in `except UniqueViolation`. A constraint error raised inside `apply_payment` would then be reported as "already processed", and a real payment would be lost.

### 13.2 Design for "at least once," not "exactly once"

Most queues guarantee at-least-once delivery. "Exactly once" is usually an illusion. The practical target is: **safe repeated execution.** The agent designs jobs so that the second run is harmless, rather than assuming a second run will not happen.

**Common mistake:** the agent writes a job that appends a row or sends an email with no dedupe key, assuming each message arrives once. The first retry double-sends.

## Chapter 14: Handle Time Carefully

Time bugs are common, expensive, and easy for an agent to introduce because the wrong code works on the author's machine in the author's timezone.

Generated backend code should:

- store timestamps in UTC, in timezone-aware types
- never assume the server's local timezone
- never compare formatted date strings
- distinguish created, updated, effective, and expiration times — they are different fields with different meanings
- never trust client-supplied time for security decisions (token expiry, rate windows)
- handle daylight-saving transitions where relevant
- make scheduled jobs safe after a missed or duplicated run

```python
# WRONG — naive local time; ambiguous, non-comparable across zones/DST
created_at = datetime.now()

# RIGHT — explicit UTC, timezone-aware
created_at = datetime.now(timezone.utc)
```

Time is part of the data model. The agent treats it that way.

**Common mistake:** mixing naive and aware datetimes, or storing local time, so comparisons silently go wrong twice a year and across regions.

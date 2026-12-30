# Performance and caching

**Apply:** adding a list, a loop that touches a database or network, a cache, or work on a busy path.  
**Skip:** reading or writing a single row by key.  
**See also:** data-concurrency (indexes), api-contracts (pagination), resilience (load shedding).

## Rules

- **PERF-01** — Bound every read. No unbounded query on a table that grows. (§20.2)
- **PERF-02** — No database or network call inside a loop; join, batch, or use bounded concurrency. (§20.1, 21)
- **PERF-03** — State the cost of a hot path when it is not obvious. (§21)
- **PERF-04** — Do not add infrastructure the current scale does not need. (§20)
- **PERF-05** — **Always.** Never cache private data under a key that omits the user and tenant. (§22.1)
- **PERF-06** — Define expiry, invalidation and outage behavior before adding a cache. (§22.2)

## Chapter 20: Design for Scale Without Overbuilding

Scalability starts with avoiding obvious traps, not with premature distributed architecture. The agent should not write code that works only for sample data, and should not build a queue, a cache, and a sharded datastore for a feature that will serve a hundred rows.

Scalable backend code should: paginate large result sets, avoid unbounded reads, avoid loading large datasets into memory, avoid N+1 queries, use indexes intentionally, keep expensive work out of request paths, use queues for slow or retryable work, avoid hidden global state, support horizontal scaling, and avoid duplicate side effects.

The design questions: How large can this dataset get? How often does this endpoint run? What work must finish during the request, and what can run asynchronously? What needs strong consistency, and what tolerates delay? What happens if two callers do this at once?

### 20.1 The N+1 query

```python
# WRONG — 1 query for orders, then 1 per order: 1 + N queries
orders = db.query(Order).all()
for o in orders:
    print(o.customer.name)   # each access triggers a separate query

# RIGHT — one query with a join/eager load, and a bounded page (see 20.2)
orders = (
    db.query(Order)
    .options(joinedload(Order.customer))
    .filter(Order.id > after_id)
    .order_by(Order.id)
    .limit(page_size)
    .all()
)
```

N+1 is invisible on ten rows and catastrophic on ten thousand. It is the most common scale defect in agent-written code, because it reads naturally and passes small tests.

### 20.2 Bound every read

No query returns "all rows" of a table that grows with usage. Lists are paginated; batch jobs page through in chunks. An unbounded `SELECT *` is a future out-of-memory crash with a fixed date attached.

A scalable design stays simple where simple is enough. The first scalability win is usually a clean design with bounded work, not extra infrastructure.

## Chapter 21: Understand Performance Cost

Performance should be reasoned about before it becomes an incident. For each important path, the agent should know the rough cost: number of database queries, number of remote calls, memory use, CPU cost, lock duration, growth with input size, and behavior under concurrency.

The agent avoids: N+1 queries, unbounded result sets, large synchronous transformations, repeated remote calls in a loop, long transactions, excessive locking, missing indexes, inefficient serialization, unnecessary polling, and memory-heavy processing.

```python
# WRONG — a remote call inside a loop: latency multiplies by N
for user in users:
    profile = api.fetch_profile(user.id)   # N sequential network round-trips

# RIGHT — one batched call (or bounded concurrency)
profiles = api.fetch_profiles([u.id for u in users])
```

The agent should state the complexity of a hot path when it is not obvious: "this is O(users × tags); for large accounts move the tag lookup into the query." Naming the cost lets a reviewer judge whether it matters.

**Common mistake:** placing a database or network call inside a loop. It is the performance equivalent of the N+1 query and just as easy to write by accident.

## Chapter 22: Cache Without Breaking Correctness

A cache can improve performance and can also serve the wrong data to the wrong caller. A cache is a correctness risk before it is a performance gain.

Before adding a cache, the agent defines: the cache key, the cache scope, the expiration policy, the invalidation strategy, the data sensitivity, tenant isolation, stale-read tolerance, failure behavior, memory limits, and stampede protection.

### 22.1 Never cache private data under a shared key

```python
# WRONG — every user gets whoever's dashboard was cached first
cache.set("dashboard", render_dashboard(user))

# RIGHT — the key includes the identity (and tenant) the data belongs to
cache.set(f"dashboard:{user.org_id}:{user.id}", render_dashboard(user), ttl=60)
```

### 22.2 Invalidation is the hard part

A cache without an invalidation plan serves stale data indefinitely. The agent decides up front how cached entries are invalidated or expired, and what happens on a cache miss or a cache outage (fall through to the source — visibly, per Chapter 6, not silently).

**Common mistake:** caching to "make it fast" without a key scheme or invalidation strategy, producing cross-user data leaks or stale results that are harder to debug than the slowness they replaced.

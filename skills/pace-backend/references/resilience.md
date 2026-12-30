# Resilience

**Apply:** calling anything over a network, consuming a queue, or changing startup, shutdown or health checks.  
**Skip:** there are no outbound calls, queues or lifecycle changes.  
**See also:** integrations-webhooks (adapters, timeouts), failures-and-errors (fallbacks), jobs-side-effects.

## Rules

- **RES-01** — Bound retries, back off with jitter, and retry at one layer only. (§41.1)
- **RES-02** — Set a deadline at the edge and pass the remaining time downstream. (§41.2)
- **RES-03** — Stop calling a dependency that keeps failing, and isolate its resources. *Skip if:* calls are rare and cheap. (§41.3)
- **RES-04** — Bound every queue and refuse work that cannot be finished. (§41.4)
- **RES-05** — Drain in-flight work on shutdown; keep liveness and readiness separate. (§41.5)

## Chapter 41: Build for Dependency Failure

Chapter 16 puts each integration behind an adapter with a timeout. That contains one slow call. This chapter covers what happens when a dependency stays slow or down while traffic keeps arriving: without limits, retries multiply the load, threads and connections fill up, and one failing service takes its callers with it.

### 41.1 Bound retries and add jitter

Retry only failures that may be temporary, only on operations that are safe to repeat (Chapters 6.4 and 13), and only a few times. Space the attempts with exponential backoff and random jitter, so clients that failed together do not retry together.

```python
# RIGHT — bounded, jittered, limited to retryable errors, and visible
def call_with_retry(operation, *, attempts=3, base=0.2, cap=5.0):
    for attempt in range(1, attempts + 1):
        try:
            return operation()
        except RetryableDependencyError as e:
            if attempt == attempts:
                raise
            delay = random.uniform(0, min(cap, base * 2 ** (attempt - 1)))
            log.warning("dependency.retry", attempt=attempt, delay=delay, error=str(e))
            time.sleep(delay)
```

- Honor `Retry-After` when the dependency sends it.
- Retry at one layer only. Three layers that each make three attempts turn one request into twenty-seven calls.
- Under a sustained failure, cap retries as a share of total traffic.

### 41.2 Pass deadlines along

A timeout on each call is not a limit on the request. Set a deadline at the edge, pass the remaining time to each downstream call, and stop work once the caller has given up. An inner timeout longer than the outer one does work nobody will receive.

### 41.3 Stop calling what is down

A circuit breaker stops sending requests to a dependency after repeated failures, fails fast for a period, then lets a few trial calls through to see whether it has recovered. Emit a metric and a log line when it changes state.

A bulkhead gives each dependency its own limited pool of connections or workers, so one slow service cannot consume them all.

An open circuit returns a clear dependency error or an explicit, logged degradation (Chapter 6.6). It never returns invented data.

### 41.4 Refuse work you cannot finish

Every queue and buffer has a maximum size. When it is full, slow the producer or reject new work with `429` or `503` and a `Retry-After`. Accepting unlimited work does not serve more users; it makes everyone wait until everyone times out. Shed the least important traffic first.

### 41.5 Shut down gracefully

Deployments and autoscaling stop instances every day. On a termination signal: fail the readiness check, stop accepting new work, finish or safely release what is in flight within the platform's grace period, then close connections and exit. A job that is interrupted must return to the queue, not disappear.

Liveness and readiness answer different questions. Liveness means "restart me". Readiness means "do not send me traffic". A liveness check that calls the database will restart every instance when the database has a bad minute.

**Common mistake:** the agent adds a retry loop with a fixed one-second sleep at several layers and calls the code resilient. During an outage this multiplies traffic to the failing service and makes recovery slower.

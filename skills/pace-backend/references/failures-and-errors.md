# Failures and errors

**Apply:** writing any `try`/`except`, default value, retry, stub, or error response.  
**Skip:** the change has no failure path or default, such as a rename.  
**See also:** resilience (dependencies that stay down), api-contracts (error format), jobs-side-effects (safe retries).

## Rules

- **FAIL-01** — **Always.** Never swallow an exception. Catch only what you can handle; let the rest propagate. (§6.1)
- **FAIL-02** — Do not default away missing data. *Skip if:* absence has a real, intended meaning, such as an optional description. (§6.2)
- **FAIL-03** — **Always.** Never return fabricated, mock or placeholder data from a real code path. (§6.3)
- **FAIL-04** — Retry only idempotent operations, or ones guarded by an idempotency key. (§6.4)
- **FAIL-05** — Fail fast on invalid configuration or state. (§6.5)
- **FAIL-06** — A legitimate fallback is intentional, scoped, logged and visible. (§6.6)
- **FAIL-07** — Classify errors and map each to the right status; do not flatten them to 500. (§8.1)
- **FAIL-08** — **Always.** Show users a safe message; give operators the detail. Never expose stack traces. (§8.3)

## Chapter 6: No Fallbacks, No Silent Defaults, No Fake Success

This chapter is a direct response to the way AI agents most often introduce hidden bugs: they make code *appear* to work by swallowing the conditions that should have made it fail.

A fallback is any code path that masks a failure instead of surfacing it: a default value substituted for missing data, an exception caught and discarded, a stub that returns plausible output, a retry that hides a permanent error, a try/except that turns a crash into a wrong answer. Fallbacks feel helpful. They are usually the opposite: they convert a loud, locatable failure into a quiet, untraceable one that surfaces later as corrupted data or a confused user.

The principle: **fail loudly, early, and close to the cause. Do not paper over the unknown.**

### 6.1 Do not swallow exceptions

```python
# WRONG — the error vanishes; the caller gets None and never knows why
def get_user(user_id):
    try:
        return db.query(User).filter_by(id=user_id).one()
    except Exception:
        return None

# RIGHT — distinguish the cases the caller actually needs to handle,
# and let the unexpected ones propagate
def get_user(user_id: UserId) -> User:
    try:
        return db.query(User).filter_by(id=user_id).one()
    except NoResultFound:
        raise UserNotFound(user_id)   # an expected, meaningful outcome
    # DB connection errors, programming errors, etc. propagate on purpose:
    # the caller and the error tracker should see them.
```

A blanket `except Exception: return None` does not handle errors. It deletes them. The next reader cannot tell whether None means "no such user," "the database is down," or "there is a bug in this function."

### 6.2 Do not default away missing data

```python
# WRONG — a missing price silently becomes free
price = product.get("price", 0)
total = price * quantity

# RIGHT — a missing price is a data integrity problem; treat it as one
if "price" not in product:
    raise InvalidProductData(f"product {product['id']} has no price")
total = product["price"] * quantity
```

Defaulting price to 0 does not prevent a bug; it bills a customer nothing and hides the cause. A default is only legitimate when the absent value has a real, intended meaning (for example, an optional description that defaults to empty). It is never legitimate as a way to avoid thinking about why the value is missing.

### 6.3 Never fabricate data to make a path succeed

This is the most dangerous fallback an agent produces. When the agent cannot fetch real data, it must not invent it.

```python
# WRONG — the integration is hard, so the agent fakes it
def get_exchange_rate(base, quote):
    try:
        return rates_api.fetch(base, quote)
    except Exception:
        return 1.0   # catastrophic: silently treats every currency as equal

# WRONG — placeholder data left in a real code path
def get_recommendations(user_id):
    # TODO: wire up the real model
    return ["item_1", "item_2", "item_3"]
```

If the agent cannot implement something for real, it does not return convincing fake output. It either implements it correctly, or it raises a clear `NotImplementedError`, or it stops and says what is blocking it. Fake data that looks real is how silent corruption reaches production.

### 6.4 No catch-all retries on non-idempotent operations

```python
# WRONG — retrying a charge may bill the customer multiple times
for attempt in range(3):
    try:
        charge_card(amount)
        break
    except Exception:
        continue
```

Retries are only safe on operations that are idempotent or guarded by an idempotency key (Chapter 13). A blind retry loop around a side effect is a fallback that turns one failure into several real ones.

### 6.5 Fail fast on invalid configuration and state

If a required environment variable is missing, the service should refuse to start — not boot with a guessed default and fail mysteriously under load (Chapter 24). If an object is in a state that makes an operation invalid, the code raises a clear conflict error rather than proceeding on partial assumptions.

### 6.6 When a fallback is legitimate, it is explicit and observed

Real systems do sometimes degrade gracefully: serving stale cache when a dependency is down, showing a default avatar, queueing work when a downstream is unavailable. The difference between a legitimate degradation and a dangerous fallback is that the legitimate one is **intentional, scoped, logged, and visible**:

```python
# ACCEPTABLE — degradation is a deliberate product decision, and it is loud
try:
    profile = profile_service.get(user_id)
except ProfileServiceUnavailable:
    metrics.increment("profile.degraded")
    log.warning("profile service unavailable; serving minimal profile", user_id=user_id)
    profile = MinimalProfile(user_id)   # a defined, safe, documented fallback
```

The test is simple: a fallback you would be comfortable explaining in an incident review is fine. A fallback that exists so the code stops throwing — so it *looks* done — is a defect.

**Common mistake:** the agent wraps uncertain code in try/except, returns a default, and the work looks complete. It is not complete; it is broken in a way that will not be discovered until the data is wrong. The correct instinct under uncertainty is to surface the uncertainty, not to bury it under a plausible value.

## Chapter 8: Handle Errors Deliberately

Networks time out. Databases reject writes. APIs return bad payloads. Queues retry. Users send garbage. The agent writes failure paths with the same care as success paths.

### 8.1 Classify errors; do not flatten them

Error handling should distinguish:

- validation errors (caller sent bad input — 400)
- authentication errors (caller is unidentified — 401)
- authorization errors (caller may not do this — 403)
- not-found errors (404)
- conflict errors (state does not allow this — 409)
- rate-limit errors (429)
- dependency failures (a downstream is down — 502/503)
- transient infrastructure failures (retryable)
- internal programming errors (a bug — 500)

```python
# A typed error hierarchy maps cleanly to responses and to caller behavior
class AppError(Exception): ...
class ValidationError(AppError): status = 400
class Unauthorized(AppError): status = 401
class Forbidden(AppError): status = 403
class NotFound(AppError): status = 404
class Conflict(AppError): status = 409
class DependencyError(AppError): status = 502; retryable = True
```

### 8.2 What the agent must not do

- It must not swallow exceptions silently (Chapter 6).
- It must not expose stack traces or internal messages to users.
- It must not turn every failure into a generic 500 — that erases the information the caller needs to react.
- It must not retry unsafe operations without idempotency.

### 8.3 Separate the user message from the operator detail

```python
# RIGHT — user gets a safe message; operators get the full context
except DependencyError as e:
    log.error("payment provider failed", error=str(e), order_id=order.id)
    raise HTTPException(502, detail="Payment provider is temporarily unavailable.")
```

For each error path, the code makes clear: what failed, whether the caller can fix it, whether retrying is safe, what should be logged, what should be hidden, and whether partial state remains.

**Common mistake:** the agent writes one broad handler that catches everything and returns 500 with the exception text. This both leaks internals and destroys the distinctions callers depend on (a 409 and a 400 are not the same to a client).

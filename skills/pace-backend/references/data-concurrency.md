# Data integrity and concurrency

**Apply:** writing to a database, changing a balance, quota, booking or status, storing money, or adding an index.  
**Skip:** the change only reads data and adds no index.  
**See also:** jobs-side-effects (events and retries), migrations (schema changes), performance-caching (query cost).

## Rules

- **DATA-01** — Enforce important invariants with database constraints, not one `if` in one handler. (§9.1)
- **DATA-02** — Put writes that must succeed or fail together in one transaction. (§9.2)
- **DATA-03** — Store money as integer minor units or fixed-precision decimal, with its currency. (§9.3)
- **DATA-04** — Choose indexes from real queries and check the plan. (§9.4)
- **DATA-05** — Never read, modify and write shared state without a lock, a conditional write or a version check. (§10.1, 10.2)
- **DATA-06** — Know the isolation level; retry the whole transaction after a serialization failure or deadlock. (§10.3, 10.4)
- **DATA-07** — Keep transactions short and free of network calls; bound the connection pool. (§10.4)
- **DATA-08** — Define allowed state transitions in one place. *Skip if:* the entity has no lifecycle. (§11)

## Chapter 9: Protect Data Integrity

Backend systems protect state. Losing, corrupting, duplicating, or leaking data is a serious failure — often the worst kind, because it is discovered long after it happened and may be unrecoverable.

The agent uses the database and the application together to protect invariants. It considers: constraints, unique indexes, foreign keys, transactions, idempotency, concurrency, race conditions, partial writes, rollback behavior, migration safety, and backup assumptions.

### 9.1 Enforce invariants at the lowest reliable layer

Application validation improves the caller experience. Domain validation protects business logic. **Database constraints protect the final state** — they hold even when a new code path, a migration script, or a buggy job forgets the application rule.

```sql
-- The database guarantees this, regardless of which code path writes
ALTER TABLE memberships
  ADD CONSTRAINT uq_user_org UNIQUE (user_id, org_id);

ALTER TABLE accounts
  ADD CONSTRAINT non_negative_balance CHECK (balance >= 0);
```

An important rule must not depend on one fragile if in one handler. If "a user can only have one membership per org" matters, a unique index enforces it — so the rule survives the next handler an agent adds.

### 9.2 Use transactions for multi-step writes

If two writes must both happen or neither should, they belong in one transaction. The agent must not leave the door open to half-applied state.

```python
# RIGHT — both rows commit together, or neither does
with db.begin():
    # Lock the row: without this, two transfers can read the same balance (Chapter 10)
    account = db.query(Account).filter_by(id=account_id).with_for_update().one()
    if account.balance < amount:
        raise Conflict("insufficient funds")
    account.balance -= amount
    ledger.add(Transfer(account_id=account.id, amount=-amount))
# A crash between the two writes leaves no partial state.
```

**Common mistake:** the agent writes two separate `save()` calls with no transaction, so a failure between them leaves the system in a state the domain says is impossible (money debited but no ledger entry). The database will happily hold that contradiction forever.

### 9.3 Store money exactly

Binary floating point cannot represent most decimal amounts, so sums drift. Store money as an integer count of minor units or as a fixed-precision decimal, and always store the currency beside it.

```python
# WRONG — binary floats: this is False
0.1 + 0.2 == 0.3

# RIGHT — exact, with the currency attached
@dataclass(frozen=True)
class Money:
    amount_minor: int   # 1999 means 19.99 in a two-decimal currency
    currency: str       # ISO 4217 code, for example "EUR"
```

Not every currency has two decimal places, so the number of minor units comes from the currency, not from a hardcoded 100. Rounding is a business rule: decide where it happens and test it.

### 9.4 Index for the queries that exist

An index is chosen from a real query, not added to a column because it looks important.

- Order a composite index to match the query: equality columns first, then the range or sort column.
- In a tenant-scoped table, most useful indexes start with the tenant column.
- Check that foreign keys used in joins and deletes are indexed. Some databases do not do this automatically.
- Read the query plan on realistic data volumes before and after.
- Every index slows writes and takes storage. Remove the ones nothing uses.

## Chapter 10: Handle Concurrency on Purpose

Backend systems process concurrent requests. Code that assumes one caller at a time will eventually break, and it will break in production, under load, in a way local tests never showed.

The agent identifies operations that can conflict — payments, inventory, quotas, account state, bookings, balances, metering, permission changes, subscription changes, workflow transitions — and chooses a concurrency control on purpose.

### 10.1 The classic race: read-modify-write

```python
# WRONG — two concurrent requests both read 1 seat left and both succeed
seats = event.available_seats          # both read 1
if seats > 0:
    event.available_seats = seats - 1   # both write 0; two seats sold, one left
    db.save(event)
```

```sql
-- RIGHT — let the database serialize it atomically
UPDATE events
   SET available_seats = available_seats - 1
 WHERE id = :event_id AND available_seats > 0;
-- 0 rows affected → sold out. The check and the decrement are one atomic step.
```

### 10.2 Tools to choose from

Transactions, row-level locks (`SELECT ... FOR UPDATE`), optimistic concurrency (a version column checked on write), unique constraints, idempotency keys, explicit state transitions, compare-and-swap updates, and queue serialization where strict ordering is required.

```python
# Optimistic concurrency: the write fails if someone else changed the row first
updated = db.execute(
    "UPDATE orders SET status = :new, version = version + 1 "
    "WHERE id = :id AND version = :expected",
    {"new": "shipped", "id": order_id, "expected": current_version},
)
if updated.rowcount == 0:
    raise Conflict("order was modified by another request")
```

**Common mistake:** the agent writes the read-modify-write version because it passes every test that runs one request at a time. Race conditions are invisible to single-threaded tests. The agent must reason about concurrency from the design, not wait for tests to reveal it — they will not.

### 10.3 Know the isolation level

A transaction does not make concurrent code safe by itself. What it prevents depends on the isolation level, and defaults differ: PostgreSQL defaults to `READ COMMITTED`, MySQL's InnoDB to `REPEATABLE READ`.

Under `READ COMMITTED`, two transactions can both read a value, both decide, and both write. Either lock the rows, make the write conditional, or raise the isolation level. At `SERIALIZABLE`, the database may abort a transaction to preserve correctness, so the caller must be ready to retry the **whole** transaction, including its reads, and the transaction must contain no external side effects.

### 10.4 Avoid deadlocks and pool exhaustion

- Lock rows in a consistent order, such as ascending primary key, on every code path.
- Keep transactions short. Never hold one open across a network call.
- Treat a deadlock error as retryable: roll back, then retry the whole transaction a bounded number of times.
- Size the connection pool from the database's limit: instances × pool size must stay below the maximum connections, with room for migrations and operators.
- Set a timeout for acquiring a connection, so a saturated pool fails visibly instead of queueing forever.

## Chapter 11: Make State Machines Explicit

Many backend workflows depend on lifecycle states: pending, active, suspended, failed, cancelled, completed. When state transitions are scattered across handlers as loose string comparisons, illegal transitions become inevitable.

A good state model defines: the allowed states, the allowed transitions, the explicitly invalid transitions, the side effects of each transition, the authorization rules per transition, audit requirements, rollback behavior, and the terminal states.

```python
# RIGHT — transitions are data, not scattered conditionals
TRANSITIONS = {
    "pending":   {"active", "cancelled"},
    "active":    {"suspended", "cancelled", "completed"},
    "suspended": {"active", "cancelled"},
    "cancelled": set(),    # terminal
    "completed": set(),    # terminal
}

def transition(sub: Subscription, target: str) -> None:
    if target not in TRANSITIONS[sub.status]:
        raise Conflict(f"cannot move subscription from {sub.status} to {target}")
    sub.status = target
```

This makes "you cannot reactivate a cancelled subscription" a single enforced rule instead of a condition each handler must remember to check.

**Common mistake:** the agent represents state as a free-form string and updates it directly wherever convenient. Six handlers later, nothing prevents `completed → active`, and the bug is a data problem, not a code problem.

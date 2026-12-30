# Code craft

**Apply:** creating a module, class or abstraction, adding a dependency, or restructuring code.  
**Skip:** editing a few lines inside an existing, well-formed function.  
**See also:** patterns (choosing a design), process (conventions).

## Rules

- **CRAFT-01** — Separate concerns that change for different reasons; keep handlers thin. (§26)
- **CRAFT-02** — Earn abstractions. Do not build one for a single use. (§27.1)
- **CRAFT-03** — Write plain code another engineer can read once and trust. (§28)
- **CRAFT-04** — Comment on reasons, not syntax. (§29)
- **CRAFT-05** — **Always.** Never disguise unfinished work as complete. (§29)
- **CRAFT-06** — Add a dependency only when it earns its risk, and confirm that it exists under that name. (§30)

## Chapter 26: Keep Modules Small and Purposeful

Backend systems decay when too many responsibilities collect in one file. The agent separates concerns that change for different reasons:

- transport (HTTP/gRPC handling)
- request validation
- authentication
- authorization
- domain logic
- persistence
- external service calls
- background job execution
- configuration
- observability
- error mapping

A controller should not become the domain layer. A database model should not become a workflow engine. A background job should not copy business rules out of a service. A module should have a clear reason to exist and a single clear reason to change.

```python
# WRONG — the handler does transport, validation, authz, domain logic, and SQL
@router.post("/transfers")
def transfer(req):
    if req.amount <= 0: ...            # validation
    if not user.is_admin: ...          # authz
    db.execute("UPDATE accounts ...")  # persistence
    db.execute("INSERT INTO ledger ...")
    send_email(...)                    # side effect
    return {...}

# RIGHT — each layer has one job; the handler orchestrates
@router.post("/transfers")
def transfer(req: TransferRequest, user = Depends(current_user)):
    authorize(user, "transfer.create", account_id=req.from_id)   # this account, not any account
    result = transfer_service.execute(user, req.from_id, req.to_id, req.amount)
    return TransferResponse.from_domain(result)
```

The handler stays thin; the testable, reusable logic lives in the service.

**Common mistake:** the agent puts everything in the handler because it is the shortest path to a working endpoint in one file. It works once and becomes unmaintainable the moment a second endpoint needs the same logic — which it then copies, and now the business rule lives in two places that will drift apart.

## Chapter 27: Make Extension Safe

Backend code should be changeable without rewriting half the system. Extensibility comes from stable contracts and narrow interfaces — not from speculative generality.

Extensibility comes from: clear interfaces, explicit data contracts, dependency injection where useful, narrow public APIs, composable services, versioned external APIs where needed, migration-safe database changes, and feature flags for risky rollouts.

### 27.1 Earn abstractions; do not pre-build them

The agent does not create abstractions before the system needs them. A "flexible, configurable, plugin-based" framework written for a single current use case is not extensibility — it is complexity that makes every future change harder while serving no real second case.

The right abstraction is the one that makes the *next real change* safer, introduced when that change is actually in view. Three concrete implementations reveal the right interface; zero implementations reveal only the agent's guess.

```python
# WRONG — a generic engine invented for one report type
class ReportEngine:
    def __init__(self, strategy, formatter, pipeline, hooks, plugins): ...
# ...used in exactly one place, for one report, configured one way.

# RIGHT — a plain function now; extract an interface when the second case arrives
def build_sales_report(period: DateRange) -> SalesReport: ...
```

**Common mistake (over-engineering):** the agent reaches for inheritance hierarchies, generic managers, configuration-driven behavior, and design patterns for a problem that a function and a couple of types would solve. Premature abstraction is as harmful as no abstraction; it is just harder to undo.

## Chapter 28: Write Code Humans Can Maintain

AI-generated code is read, reviewed, debugged, and changed by people. The agent writes clear, ordinary code.

Readable backend code has: precise names, small functions, explicit control flow, limited nesting, clear module boundaries, little magic, useful comments, consistent formatting, idiomatic language use, and predictable patterns.

```python
# WRONG — clever, dense, unexplained
r = [x for s in data for x in s if x.v > t and not x.d][:n] or default

# RIGHT — plain and inspectable
active = [
    item
    for section in data
    for item in section
    if item.value > threshold and not item.deleted
]
return active[:limit] if active else default_items
```

Clever code is rarely the right default. The safest code is the code another engineer can read once and trust. The agent optimizes for the reader, not for the fewest characters.

**Common mistake:** the agent produces a dense one-liner or a deeply nested conditional because it is technically correct, when an explicit, slightly longer version would be far easier to review and change.

## Chapter 29: Use Comments for Reasons

Comments explain decisions, constraints, and tradeoffs — the *why* the code cannot show. A comment that restates the code adds noise; a comment that captures intent prevents the next person from "fixing" something on purpose.

```python
# WEAK — restates the obvious
i += 1   # increment i

# USEFUL — captures a decision the code cannot show
# Capture payment outside the receipt transaction: capture can succeed even if
# receipt generation fails, and we must never roll back a successful charge.
```

Comments should cover: business rules, security constraints, concurrency concerns, integration quirks, migration risks, operational assumptions, and non-obvious tradeoffs. Clear code carries most of the meaning; comments carry what the code cannot.

The agent also does not leave `# TODO` or `# FIXME` placeholders inside code paths that are presented as finished. An unfinished path is either finished, or clearly flagged as unfinished to the human — never disguised as complete (Chapter 6, Chapter 33).

**Common mistake:** comments that narrate the syntax line by line, paired with an absence of comments at exactly the non-obvious decisions where one was needed.

## Chapter 30: Add Dependencies Carefully

Every dependency becomes part of the system's security, maintenance, and operational risk. The agent adds one only when it provides clear value and fits the project.

Before adding a dependency, the agent considers: maintenance status, security history, license compatibility, ecosystem adoption, transitive dependencies, operational complexity, existing project alternatives, and whether the standard library or an already-present library is enough.

The agent does not pull in a package to avoid writing a small amount of straightforward code. It does not add a second library for a job an existing dependency already does. And it does not invent a dependency: every imported package must actually exist and be the genuine, correctly named one — a hallucinated or typo-squatted package name is both a build failure and a supply-chain risk.

**Common mistake:** the agent adds a heavyweight dependency for a ten-line task, introduces a second HTTP client or validation library the project did not need, or imports a package that does not exist under that name. Each is avoidable by checking what the project already has.

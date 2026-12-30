# Choosing patterns

**Apply:** introducing a design pattern, a new service, a queue, a cache or a second data model, or designing a new backend.  
**Skip:** following a pattern the project already uses.  
**See also:** code-craft (abstractions), jobs-side-effects (outbox, sagas), performance-caching.

## Rules

- **PAT-01** — Name the problem, the simplest alternative, and why it is not enough, before adding a pattern. (§43)
- **PAT-02** — Default to a modular monolith and one relational database for a new backend. (§43.2)
- **PAT-03** — Choose consistency per operation. Never decide security or money from stale data. (§43.3)
- **PAT-04** — Record why a pattern was introduced. *Skip if:* the project already uses it for this problem. (§43.4)

## Chapter 43: Choose Patterns by Problem

A design pattern is a trade: it solves a specific problem and adds moving parts. Agents know many patterns, and that is the risk. They are easy to generate, and look professional whether or not the problem exists.

Before introducing one, the agent can state in a sentence the problem it solves *here*, the simplest alternative, and why that alternative is not enough. If the project already uses a pattern for this problem, use that one (Chapter 5).

### 43.1 The decision table

| Problem | Consider | Avoid when | Cost you accept |
|---|---|---|---|
| A state change must also publish an event | Outbox (Chapter 12) | Nothing outside the database needs to know | A relay to run; consumers see duplicates |
| A workflow spans several services | Saga (Chapter 12) | One database transaction can cover it | Intermediate states are visible; compensations can fail |
| A vendor API may change or fail | Adapter (Chapter 16) | Rarely; keep it thin | One more layer |
| Domain logic is tangled with queries | Repository | The ORM already gives a clean, testable boundary | Can hide inefficient queries |
| Business rules are spread over handlers | Service layer or domain model | Plain create, read, update and delete with no rules | More types to maintain |
| Several real variants of one behavior | Strategy | There is one variant today (Chapter 27) | Indirection when reading |
| The same data is read far more than written | Cache-aside (Chapter 22) | An index or better query is enough | Staleness and invalidation |
| Reads and writes need very different models | CQRS | An index, view or read replica would solve it | Two models and lag between them |
| Full history is a business requirement | Event sourcing | An audit table is enough | Schema evolution and replay, permanently |
| Slow work blocks a request | Queue and worker (Chapter 13) | It finishes quickly and must be confirmed now | Eventual completion; status to expose |
| A dependency fails for minutes at a time | Circuit breaker (Chapter 41) | Calls are rare | State to tune and monitor |
| Replacing a legacy system | Strangler fig: route one capability at a time | It is small enough to replace in one step | Two systems for a while |
| Teams need independent deployment | Microservices | A modular monolith works | Network failure between every module |

### 43.2 Start with the simplest structure that holds

For a new backend, the default is one deployable application, with modules that have clear boundaries, and one relational database. It keeps transactions simple and boundaries cheap to move. Split out a service when there is a present, stated reason: a different scaling profile, a separate team, or an isolation requirement.

### 43.3 Match the consistency to the operation

Decide for each operation whether readers must see the result immediately. Balances, permissions and inventory usually need strong consistency. Feeds, counts and search indexes usually tolerate delay. When data may be stale, say so in the contract, and never make a security or money decision from a stale copy.

### 43.4 Record the decision

When a pattern is introduced, leave a short record: the problem, the options considered, the choice and what would change it. The next engineer needs to know whether the reason still applies.

**Common mistake:** the agent proposes microservices, CQRS and an event bus for an application with one team and a few hundred users. Each piece is defensible alone. Together they create a distributed system nobody needed.

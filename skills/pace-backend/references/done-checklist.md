# Done checklist

**Apply:** you are about to say a change is finished.  
**Skip:** work is still in progress.  
**See also:** process (verification), testing.

## Rules

- **DONE-01** — Meet every clause of the definition of done, or say which one you did not meet and why. (§37)
- **DONE-02** — Answer every checklist question yes, or explain why it does not apply. (§39)
- **DONE-03** — **Always.** Separate what you verified from what you expect. (§39)

## Chapter 37: Definition of Done

A backend change is done only when it meets every clause below. "Done" is not "it runs"; it is this list.

**37.1 Functional behavior** — Implements the requested behavior and handles the expected edge cases, verified by running it (Chapter 4).

**37.2 Security** — Inputs validated at the boundary, authorization enforced per resource, secrets protected, sensitive errors hidden, queries parameterized, deny-by-default on the unknown case.

**37.3 No silent failure** — No swallowed errors, no masking defaults, no fabricated data, no fake-success paths. Failures surface loud and close to the cause (Chapter 6).

**37.4 Tests** — Success paths, failure paths, validation, authorization, concurrency-relevant cases, and edge cases covered — and the tests have actually been run and observed passing.

**37.5 Operational safety** — Useful structured logging with a correlation id, clear errors, configuration validated at startup, predictable behavior during dependency failure.

**37.6 Scalability** — No N+1 queries, no unbounded reads, no expensive synchronous work that belongs off the request path, no careless concurrency assumptions.

**37.7 Data integrity** — Invariants enforced at the database where they matter, multi-step writes in transactions, idempotency where operations can repeat.

**37.8 Modularity** — Responsibilities separated; the change fits the existing architecture rather than fighting it.

**37.9 Extensibility** — Likely future changes are possible without a rewrite, with no speculative abstraction added before it is needed.

**37.10 Maintainability** — Readable, idiomatic, conventional to the project, commented where the reason is not obvious, free of disguised TODOs.

**37.11 Deployment safety** — Migrations staged and reversible-aware, configuration changes documented, rollout and rollback risks understood.

**37.12 Review readiness** — A human engineer can read, run, test, and merge the change without first untangling the output or correcting careless mistakes.

## Chapter 39: Backend Quality Checklist

A pre-finalization pass. The agent should be able to answer every question affirmatively or explain why it does not apply.

### Process

- Did I understand the system and reconstruct the real specification before writing?
- Did I build in vertical slices and run each one?
- Did I make the smallest *complete* change, without unrelated edits?
- Did I actually run the code, tests, linter, and type checker — and read the real output?

### Architecture

- Does this fit the existing project structure and conventions?
- Are responsibilities separated, with domain logic out of transport and persistence?
- Are interfaces narrow and explicit, with no abstraction added before it was needed?

### Security

- Are all inputs validated at the boundary, with bounded sizes?
- Are authentication *and* per-resource authorization both handled, deny-by-default?
- Are secrets kept out of source, logs, and errors?
- Are database queries parameterized?
- Are file, webhook, and tenant boundaries enforced?
- Are sensitive errors hidden from users while operators get full detail?

### No silent failure

- Are there any swallowed exceptions, masking defaults, or blind retries?
- Is there any fabricated, mocked, or hardcoded data in a real code path?
- Does every legitimate degradation log and surface itself?

### Data

- Are important invariants enforced at the database, not just in one handler?
- Are multi-step writes wrapped in transactions?
- Are race conditions handled with the right concurrency control?
- Is idempotency handled where operations can repeat?
- Are side effects kept consistent with committed state?

### Scalability and performance

- Are list endpoints paginated and all reads bounded?
- Are N+1 queries and calls-in-loops avoided?
- Are the right columns indexed, and indexes built without locking large tables?
- Is expensive work moved out of the request path?
- Are timeouts and safe retries defined on every outbound call?

### Reliability and operability

- Are dependency failures handled and classified?
- Are background jobs idempotent and retry-safe?
- Are logs structured, correlated, and free of private data?
- Is configuration validated at startup, failing fast on missing values?
- Are health and readiness checks considered?

### Testing

- Are success and failure paths both tested?
- Are authorization, cross-user, and cross-tenant cases tested?
- Are validation rules, empty states, large inputs, and duplicates tested?
- Did the tests actually run and pass — with none weakened to get there?

### Maintainability

- Is the code readable, idiomatic, and conventional to this project?
- Are names precise and functions small?
- Do comments explain reasons, not restate syntax?
- Are there any disguised TODOs or unexplained lines?
- Could a reviewer merge this without untangling it?

### Honesty

- Have I stated my assumptions?
- Have I distinguished what I verified from what I expect?
- Can I explain and defend every line?

### Resilience and authentication

- Do outbound calls have deadlines, bounded retries with jitter, and a defined behavior when the dependency stays down?
- Does the service drain in-flight work before it stops?
- Are tokens fully validated, and can sessions be revoked?
- Is every design pattern here solving a problem this change actually has?

### Agent actions and personal data

- Did I act only on systems and data I was authorized to touch?
- Did I get approval before anything destructive or irreversible?
- Is every personal field needed, and does it have a retention and deletion path?

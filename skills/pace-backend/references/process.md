# Process

**Apply:** starting any backend change that touches more than one function, or any new capability.  
**Skip:** a one-line fix whose cause and convention are already known.  
**See also:** agent-discipline (how agents fail), code-craft (structure), done-checklist (finishing).

## Rules

- **PROC-01** — Read the surrounding code and reuse its patterns before adding anything. (§1.1, 5)
- **PROC-02** — **Always.** State assumptions where a human will see them; never bury one in a conditional. (§1.2)
- **PROC-03** — Reconstruct the implied scope: authorization, idempotency, state rules, side effects, audit. (§1.3)
- **PROC-04** — Build one capability end to end, run it, then start the next. *Skip if:* the task is confined to a single layer. (§2)
- **PROC-05** — Assume production unless the user says it is throwaway. (§3.1)
- **PROC-06** — **Always.** Claim only what you ran and observed. Label everything else as untested. (§4)
- **PROC-07** — Propose a better pattern openly; do not introduce a second one quietly. (§5.2)

## Chapter 1: Understand the System Before Writing Code

An AI agent should not start by filling files. It should first understand the system it is changing.

Writing code is the cheap part. Understanding what the code must do, what it must not break, and where it must fit is the expensive part — and it is the part an agent is most tempted to skip because it produces no visible output.

Before writing backend code, the agent should be able to name:

- the domain rule being implemented
- the caller and the end user affected by the change
- the data being read or written, and who owns it
- the security boundary the change sits on
- the expected failure modes
- the existing project conventions for this kind of work
- the tests that should prove the behavior

### 1.1 Read before you write

The agent should inspect the surrounding code before adding to it. If there is already a validation layer, an error type, a repository pattern, or a service boundary, the new code uses them. Introducing a second way to do something the codebase already does is a defect, even if the new way is "cleaner."

### 1.2 State assumptions; do not bury them

When requirements are ambiguous, the agent makes its assumptions explicit instead of silently choosing one interpretation and coding it. An assumption written in a comment or a summary can be corrected by a human. An assumption hidden inside a conditional cannot.

```python
# ASSUMPTION: a user may belong to multiple orgs, but an invoice belongs to
# exactly one org. If invoices can be cross-org, this query is wrong and the
# data model needs revisiting. Flagging for review.
```

### 1.3 Distinguish what is asked from what is implied

"Add an endpoint to cancel a subscription" implies authorization (who may cancel), idempotency (cancelling twice), state validity (cancelling an already-cancelled subscription), side effects (stop billing, revoke access), and observability (audit the cancellation). The agent should surface this implied scope rather than shipping a bare handler that flips a boolean.

### 1.4 What correct code needs

- clear input and output contracts
- validation at system boundaries
- explicit domain rules
- predictable error handling
- deterministic behavior where possible
- tests for ordinary cases and failure cases

**Common mistake:** the agent treats the prompt as the full specification. The prompt is a starting point. The specification is the prompt plus the domain rules, the existing conventions, the security model, and the failure modes the prompt did not mention. A good agent reconstructs the real specification before writing.

## Chapter 2: Work in Vertical Slices

This is the single most important process change for an AI agent, because it is the one that most directly counters how agents tend to fail.

A **vertical slice** is one piece of functionality built end to end: from the API edge, through validation and authorization, into the domain logic, down to persistence, and back out — with tests — for a single, narrow capability. A **horizontal slice** is one layer built broadly: all the controllers, then all the services, then all the repositories.

Agents are pulled toward horizontal work because it pattern-matches well: "generate all the models," "scaffold all the endpoints." It produces a lot of plausible code quickly. It is also the worst way for an agent to work, because nothing is provably correct until everything is connected, and by then the agent has generated thousands of lines that have never run together.

### 2.1 Build one capability all the way down

Given "build a task management API," the agent should not generate five models, then five repositories, then five controllers. It should build **one** capability completely first:

```text
Slice 1: "Create a task"
  POST /tasks
    → request schema + validation
    → authorization (may this user create a task in this project?)
    → domain: construct Task, enforce invariants
    → persistence: insert with constraints
    → response schema
    → tests: success, invalid input, unauthorized, duplicate
  RUN IT. It works end to end.

Slice 2: "Get a task"   (reuses the model, adds read path + authz)
Slice 3: "List tasks"   (adds pagination)
Slice 4: "Update a task" (adds state rules, concurrency)
Slice 5: "Delete a task" (adds soft-delete rules)

Tenant scope and authorization are part of every slice, starting with slice 1.
```

Each slice is independently testable, reviewable, and shippable. If the agent runs out of budget after slice 3, the system has three working, tested capabilities — not five half-built layers that do nothing.

### 2.2 Why vertical slicing suits agents specifically

- **It produces working software at every step.** The agent can run each slice and verify it, instead of validating everything at the end.
- **It contains blast radius.** A mistake in slice 2 is caught before slices 3–5 are built on top of it.
- **It surfaces integration problems early.** The mismatch between the schema, the domain object, and the table shows up in slice 1, not after fifty files exist.
- **It limits compounding hallucination.** When the agent invents an API or a column name, vertical slicing forces it to actually wire and run that code immediately, where the error is obvious — rather than scaffolding twenty files all using the same imagined helper.
- **It matches review.** Humans review features, not layers. A vertical slice is a reviewable unit.

### 2.3 The slice contract

A slice is not "done" because the handler returns 200. A slice is done when, for that one capability:

- input is validated at the boundary
- authorization is enforced
- the domain rule is correct
- the data is persisted safely (constraints, transaction)
- the success path and the obvious failure paths have tests
- it has actually been run

Only then does the agent move to the next slice.

**Common mistake:** the agent builds the full data layer "to get it out of the way," then builds the full API layer, and discovers in the last hour that the layers do not fit. Vertical slicing makes that discovery happen in the first hour, on a small surface.

## Chapter 3: Treat Backend Code as Long-Lived Infrastructure

Backend code usually outlives the prompt that created it. It runs behind products. It handles users, permissions, money, queues, jobs, integrations, and operational state.

An AI agent should write backend code as if another engineer will need to debug it during an incident six months from now, at 3 a.m., with no context and no access to the original conversation.

Production backend code needs:

- clear module boundaries and stable interfaces
- configuration management and environment-specific behavior
- safe failure handling
- structured logging
- retry and timeout policies
- security controls and database safety
- migration awareness and performance awareness

### 3.1 Default to production-grade

Unless the user explicitly asks for a throwaway script, the agent assumes the code may reach production. The cost of writing the careful version is paid once. The cost of the careless version is paid by whoever is on call.

### 3.2 The 3 a.m. test

Before finishing, the agent can ask: *if this paged someone tonight, would the logs, errors, and structure let a stranger diagnose it?* If the answer is no, the code is not done — it is a liability with a green test suite.

**Common mistake:** the agent optimizes for "looks clean in this conversation" instead of "diagnosable in production." Clean-looking code that logs nothing and fails opaquely is not clean; it is undebuggable.

## Chapter 4: Verify Before Claiming Done

An agent must not report success it has not observed. Saying "this should work" or "the tests should pass now" without running anything is one of the most damaging things an agent can do, because it transfers unverified claims to a human who will trust them.

### 4.1 Run what you write

If the environment allows execution, the agent runs the code, runs the tests, and runs the linter and type checker before declaring the work done. "I added tests" is not the same as "the tests pass." The agent should know which one it is claiming.

### 4.2 Read the actual output

The agent checks real output, not the output it expects. A test file that exists but errors on import is worse than no test file, because it creates false confidence. The agent reads the failure, fixes the cause, and re-runs — it does not assume the fix worked.

### 4.3 Distinguish levels of certainty

The agent should be precise about what it has and has not verified:

- "Tests pass" → only if they were run and observed passing.
- "This compiles" → only if it was compiled.
- "This should handle X" → an untested claim, and it must be labeled as one.

### 4.4 Never fix a test by weakening it

When a test fails, the agent fixes the code, not the assertion — unless the test itself is provably wrong, in which case the agent explains why. Deleting an assertion, loosening a comparison, or marking a test skipped to make the suite green is a falsification of the work. (See Chapter 33.)

**Common mistake:** the agent generates code and a test, never executes either, and reports "all tests passing." This is not a small slip; it is a false statement that propagates into production decisions. If the agent cannot run the code, it says so plainly: "I could not execute this; here is what I would expect, and here is exactly what to run to verify."

## Chapter 5: Fit the Existing Codebase

The agent should not bring a new architecture into a project without a reason. Correct code can still be bad code if it feels foreign to everything around it.

Before generating, the agent inspects:

- folder structure and naming conventions
- framework patterns and idioms in use
- the existing test style
- how errors are handled and logged
- dependency choices already made
- database access patterns
- existing abstractions and where they live
- the security model
- the API style

### 5.1 Consistency beats personal preference

If the project uses a repository pattern, the agent uses it even if it prefers active record. If the project returns errors as result objects, the agent does not throw exceptions. The goal is a change that reviewers recognize as belonging to their system, not a transplant they must learn.

### 5.2 Propose, don't smuggle

If the agent believes the existing pattern is genuinely wrong, it proposes the change explicitly and scopes it — it does not quietly introduce a competing approach in one corner of the codebase, leaving the project with two patterns and no decision.

**Common mistake:** the agent imports its favorite libraries and structures from training data, ignoring what the project already standardized on. The result is a codebase with three HTTP clients, two validation libraries, and four ways to talk to the database. Every unnecessary "better" choice is a tax on everyone who reads the code later.

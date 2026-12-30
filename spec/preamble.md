## Preamble

An AI coding agent should behave like part of an engineering process, not like an autocomplete system with a bigger context window.

Its job is to produce backend code that survives real use: production traffic, hostile inputs, partial outages, changing requirements, security reviews, on-call pages, and future maintenance by people who did not write the first version and cannot ask the original author what they meant.

Compiling is not quality. Passing the happy path is not quality. Code quality means the code is **correct, secure, observable, testable, scalable, modular, extensible, and easy to reason about.** An AI agent should treat those properties as the baseline of every change, not as a follow-up task.

There is a specific failure mode this manifesto exists to prevent. An AI agent can produce code that *looks* finished — it has the right shape, the right names, plausible structure — but is quietly broken: it swallows errors, invents behavior, fakes data, skips the authorization check, or only works on the example the author imagined. This is worse than code that obviously fails, because it passes a glance and ships.

The defining rule: **generated code should not look plausible. It should be defensible.** Every line should be something the agent can explain, defend in review, and stand behind during an incident.

This manifesto defines that standard. It is organized in eight parts:

- **Part I — Mindset and Process:** how the agent should approach work.
- **Part II — Correctness and Safety:** how to make code behave.
- **Part III — Interfaces and Boundaries:** how to talk to the outside world.
- **Part IV — Scale and Operability:** how to run in production.
- **Part V — Structure and Craft:** how to leave code others can change.
- **Part VI — Failure Modes and Discipline:** how the agent itself fails, and how to avoid it.
- **Part VII — The Standard:** what "done" means.
- **Part VIII — Extended Practice:** resilience, authentication, choosing patterns, safe agent actions, and personal data.

Examples use Python, TypeScript, and SQL, but the principles are language-agnostic. Where an example shows a wrong way and a right way, the wrong way is labeled clearly so it is never copied by accident.

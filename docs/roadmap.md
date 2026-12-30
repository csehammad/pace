# Roadmap

PACE is planned as a family of specifications. Only the backend volume exists today.

| Publication | Scope | Status |
|---|---|---|
| **PACE Backend** (Volume I) | Backend engineering | Version 0.1, public draft |
| PACE Core | Universal engineering principles | Planned |
| PACE Frontend | Frontend engineering | Planned |
| PACE Security | Secure code generation | Planned |
| PACE Infrastructure | Infrastructure and deployment | Planned |
| PACE Verification | Testing and behavioral verification | Planned |
| PACE Conformance | Evaluation and compliance criteria | Planned |

## Before version 1.0 of the backend volume

- Publish results for the tasks in [evals](../evals/README.md) across more than one agent.
- Use them to fix routing lines and remove rules that make no difference.
- Collect review from engineers who run production systems.

## How the family fits together

Each publication becomes its own skill in `skills/`, such as `pace-frontend`, so an agent loads only the area it is working in. PACE Core will be extracted from rules that prove useful in at least two areas, not written in advance (CRAFT-02). Rule ids already published will not change meaning.

## Out of scope

Guides for specific languages, frameworks and cloud providers belong in separate skills that build on PACE.

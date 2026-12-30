# Changelog

## 0.1.0 — Public Draft

First public version. It is based on *The Engineering Manifesto for AI Agents That Generate Backend Code*. All 40 original chapters are included, with their numbering unchanged.

### Added

- Chapters 41 to 45: dependency failure, authentication, choosing patterns, safe agent actions, personal data.
- New sections in existing chapters: 7.6, 7.7, 9.3, 9.4, 10.3, 10.4, 12.4, 12.5, 15.4 to 15.7, 23.4, 23.5 and 33.14, plus two groups of questions in Chapter 39.
- Rule ids, "apply" and "skip" guidance, and a routing table, so agents can load one topic at a time.

### Corrected

Agents copy examples literally, and these ones broke other rules in the manifesto:

| Section | Problem | Correction |
|---|---|---|
| 2.1 | Tenant checks appeared only in the last slice | They are part of every slice |
| 7.1 | Compared a date with the server's local date (Chapter 14) | Uses UTC |
| 9.2 | Changed a balance without a lock (Chapter 10) | Locks the row and checks the funds |
| 13.1 | Any constraint error inside the payment was treated as "already processed", losing it | Only a duplicate event id is skipped |
| 16 | A charge had no idempotency key, and gateway errors other than 402 were not handled | Adds the key and maps the errors |
| 17 | A crash between recording and queueing a webhook lost the event (Chapter 12) | Stores the event durably, then a worker processes it |
| 20.1 | The corrected query was still unbounded (20.2) | Adds a page limit |
| 26 | Authorization did not name the account (Chapter 7) | Authorizes the specific account |
| 31.1 | The last test was not valid Python | Passes a real argument instead of `...` |

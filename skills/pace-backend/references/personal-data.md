# Personal data

**Apply:** storing, sharing, exporting, retaining or deleting information about a person.  
**Skip:** no field relates to an identifiable person.  
**See also:** observability-config (logs), security-tenancy, files, jobs-side-effects (retention jobs).

## Rules

- **PII-01** — Collect only fields with a purpose that exists today. (§45.1)
- **PII-02** — Track every copy, including caches, indexes, events, backups and vendors. (§45.2)
- **PII-03** — Set a retention period and enforce it with a job. (§45.3)
- **PII-04** — Make deletion reach every copy. A soft-delete flag is not deletion. (§45.4)
- **PII-05** — Authorize, rate-limit and audit exports. (§45.5)
- **PII-06** — Encrypt, restrict and audit sensitive fields. Hashed is not anonymous. (§45.6)

## Chapter 45: Respect the Life of Personal Data

Chapter 23 keeps personal data out of logs. That is one stage. Personal data is collected, used, copied, retained and deleted, and each stage needs a decision. Legal duties vary by country and industry, so the agent raises the question and a qualified person answers it.

### 45.1 Collect less

Each personal field needs a purpose that exists today. A date of birth collected "in case" is a liability with no benefit. Prefer the narrower fact: "is over 18" instead of the birth date, if that is all the rule needs.

### 45.2 Know where it goes

Mark personal and sensitive fields in the schema or the types, so that code can treat them differently. Know every copy: replicas, caches, search indexes, analytics, exports, backups, message payloads and outside vendors. An event should carry an id, not a full profile, unless the consumer needs one.

### 45.3 Give it an end date

Decide how long each kind of data is kept and enforce it with a scheduled job that is idempotent and observed (Chapter 13). "Forever" is a decision too, and it needs a reason.

### 45.4 Make deletion real

A soft-delete flag hides data; it does not delete it. A deletion workflow must:

- reach every copy listed in 45.2, including outside vendors
- handle records that must be kept, such as invoices, by removing or pseudonymizing the personal fields
- state how backups expire, and prevent a restore from bringing deleted people back
- be safe to repeat, and leave evidence that it finished without storing the deleted data again

### 45.5 Support access and export

If people can ask for their data, build a path that finds all of it, verifies who is asking, and delivers it securely. An export endpoint is one of the most valuable targets in the system: authorize it strictly, rate-limit it and audit it.

### 45.6 Protect what you keep

Encrypt in transit and at rest, limit which roles and services can read sensitive fields, and audit access to them. Hashing an email address or phone number does not make it anonymous, because the possible values can be guessed. Use synthetic data outside production.

**Common mistake:** the agent implements "delete account" as `is_deleted = true`. The profile stays in the database, the search index, the analytics store and the mailing list, and the product now says something untrue.

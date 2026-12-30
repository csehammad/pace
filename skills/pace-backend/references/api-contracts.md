# API contracts

**Apply:** adding or changing an endpoint, a request or response shape, a status code or an error body.  
**Skip:** the change is internal and no caller can observe it.  
**See also:** security-tenancy (always read with this for endpoints), failures-and-errors, data-concurrency.

## Rules

- **API-01** — Expose domain concepts through explicit schemas. Never serialize the database model directly. (§15.1)
- **API-02** — Return errors with a stable machine-readable code and a request id. (§15.2)
- **API-03** — Use RFC 9457 problem details for new APIs. *Skip if:* the project already has a consistent error format. (§15.4)
- **API-04** — Paginate every list. Prefer cursors for large or changing data. (§15.3)
- **API-05** — Do not break published clients; version, announce and measure before removing. (§15.5)
- **API-06** — Accept idempotency keys where a duplicate request would do harm. (§15.6)
- **API-07** — Use `ETag` and `If-Match` where concurrent edits could overwrite each other. (§15.7)

## Chapter 15: Design APIs as Contracts

An API is a contract with callers the agent cannot see and cannot update. Once published, breaking it breaks them silently.

Good APIs have: consistent naming, clear resource boundaries, explicit request and response schemas, predictable status codes, a stable error format, pagination for lists, defined filtering and sorting, rate limits, idempotency for unsafe operations, and versioning where needed.

### 15.1 Expose domain concepts, not table shapes

```jsonc
// WRONG — leaks internal columns, foreign keys, and naming
{ "usr_id": 91, "pwd_hash": "...", "org_fk": 4, "is_del": 0, "addr_json": "{...}" }

// RIGHT — a stable, intentional contract
{ "id": "usr_91", "name": "Ada Lovelace", "organization": { "id": "org_4" } }
```

The response shape should not change just because someone renamed a column or added an index.

### 15.2 A stable, machine-readable error format

```jsonc
{ "error": { "code": "task_not_found", "message": "No task with that id.", "request_id": "req_abc123" } }
```

A stable code lets clients branch on errors without parsing prose. The `request_id` ties the client's error to the server's logs (Chapter 23).

### 15.3 Paginate every list, always

A list endpoint with no pagination is a latent outage: it works on ten rows in development and times out on ten million in production (Chapter 20). Cursor-based pagination is preferred for large or frequently changing datasets because offset pagination degrades and skips rows as data shifts.

**Common mistake:** the agent serializes the ORM model straight to JSON. This leaks internal fields (including, at worst, password hashes or soft-delete flags) and welds the public contract to the database schema, so every schema change becomes a breaking API change.

### 15.4 Use the standard error format for new APIs

RFC 9457 defines "problem details", a standard JSON error body served as `application/problem+json`. New APIs should use it. A project that already has a consistent error envelope, like the one in 15.2, keeps it (Chapter 5).

```json
{
  "type": "https://api.example.com/problems/task-not-found",
  "title": "Task not found",
  "status": 404,
  "detail": "No task with that id.",
  "instance": "/tasks/tsk_123",
  "code": "task_not_found",
  "request_id": "req_abc123"
}
```

`code` and `request_id` are extension members, which the RFC allows. Clients branch on `type` or `code`, never on the text.

### 15.5 Know what breaks a client

| Usually safe | Breaking |
|---|---|
| Adding an optional request field | Adding a required request field |
| Adding a response field | Removing, renaming, or retyping a field |
| Adding an endpoint | Changing a status code or error code |
| Relaxing a validation rule | Tightening a validation rule |

Adding a value to a response enum looks safe and often is not, because clients may switch over the known values. Document that enums can grow, or treat it as breaking.

For a breaking change: publish the new version beside the old one, announce a removal date, signal it in responses (the `Deprecation` and `Sunset` headers exist for this), measure who still calls the old version, and remove it only when that usage is understood.

### 15.6 Make unsafe requests repeatable

A client that times out on `POST /payments` cannot tell whether it worked. Accept an idempotency key, commonly in an `Idempotency-Key` header, on operations where a duplicate would do harm.

- Scope the key to the caller and the operation.
- Store it under a unique constraint, with a fingerprint of the request and the final response.
- Same key and same request: return the stored response.
- Same key and a different request: reject it.
- Same key while the first request is still running: return a conflict, not a second execution.
- Expire keys after a documented period.

### 15.7 Prevent lost updates over HTTP

When two people edit the same resource, the second save silently erases the first. Return an `ETag` with the resource and require `If-Match` on updates. If the version has changed, respond `412 Precondition Failed`. This is the optimistic concurrency of Chapter 10, exposed to the client.

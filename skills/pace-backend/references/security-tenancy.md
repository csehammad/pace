# Security and tenancy

**Apply:** handling external input, reading or writing user-owned or tenant-owned data, building a query, using a secret, or fetching a caller-supplied URL.  
**Skip:** the code has no external input, no stored data and no secrets.  
**See also:** authentication (who the caller is), testing (authorization tests), files, integrations-webhooks.

## Rules

- **SEC-01** — **Always.** Validate every external input at the boundary: type, shape, size, allowed values. (§7.1)
- **SEC-02** — **Always.** Authorize per resource, explicitly, close to the data access. (§7.2)
- **SEC-03** — **Always.** Never put secrets in source, tests, logs, errors, comments or examples. (§7.3)
- **SEC-04** — **Always.** Parameterize every query. Never build SQL from input strings. (§7.4)
- **SEC-05** — **Always.** Deny by default when a check fails or is uncertain. (§7.5)
- **SEC-06** — Restrict and re-check any URL supplied by a caller before fetching it. (§7.6)
- **SEC-07** — Bind requests to an explicit schema; authorize fields and functions, not only objects. (§7.7)
- **SEC-08** — **Always.** Scope every read and write of tenant-owned data to the tenant. (§19)
- **SEC-09** — Enforce tenant scope structurally, not by memory. *Skip if:* the system has no tenants. (§19.1)

## Chapter 7: Make Security Part of the First Draft

Security belongs in the first generated version, not in a later "hardening" pass that may never happen.

The agent treats external input as hostile, permissions as limited, secrets as sensitive, and dependencies as risk.

Backend code should defend against: injection, broken authentication, broken authorization, insecure direct object references, privilege escalation, unsafe deserialization, path traversal, server-side request forgery, cross-site scripting where relevant, secret leakage through logs or errors, unsafe defaults, overbroad service access, missing rate limits, and unsafe dependency use.

### 7.1 Validate inputs at the boundary

Every API handler, queue consumer, webhook endpoint, CLI entry point, and external integration validates input before using it. Validation checks type, shape, length, format, allowed values, and business constraints — at the edge, before the value reaches domain logic.

```python
# RIGHT — schema validation at the boundary, with bounded sizes
class CreateTaskRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    priority: Literal["low", "medium", "high"]
    due_date: date | None = None

    @field_validator("due_date")
    @classmethod
    def not_in_past(cls, v):
        if v and v < datetime.now(timezone.utc).date():   # UTC, not server-local time
            raise ValueError("due_date cannot be in the past")
        return v
```

Validation is not just type-checking. `max_length=200` is a denial-of-service control. The `Literal` is an allow-list. Bounds are security, not decoration.

### 7.2 Check authorization explicitly, close to the operation

Authentication identifies the caller. Authorization decides what the caller may do. They are different, and the second is the one agents most often omit.

```python
# WRONG — IDOR: any authenticated user can read any document by guessing an id
@router.get("/documents/{doc_id}")
def get_document(doc_id: str, user = Depends(current_user)):
    return db.get(Document, doc_id)

# RIGHT — authorization enforced where the data leaves the system
@router.get("/documents/{doc_id}")
def get_document(doc_id: str, user = Depends(current_user)):
    doc = db.get(Document, doc_id)
    if doc is None:
        raise NotFound()
    if not can_read(user, doc):          # explicit, close to the access
        raise Forbidden()                # (or NotFound, to avoid leaking existence)
    return doc
```

UI checks are not enough. Route-level middleware is not always enough. The backend enforces access control where the data changes or leaves the system.

### 7.3 Protect secrets

Secrets are never hardcoded and never appear in source, tests, logs, errors, comments, generated docs, or example payloads. They come from environment configuration or an approved secret manager. The agent must also avoid the subtler leak: logging a request object or exception that contains an `Authorization` header or a token field.

### 7.4 Use safe data access

Database access uses parameterized queries, safe ORM calls, or constrained query builders. String-built SQL is forbidden where any part comes from input.

```python
# WRONG — SQL injection
db.execute(f"SELECT * FROM users WHERE email = '{email}'")

# RIGHT — parameterized
db.execute("SELECT * FROM users WHERE email = :email", {"email": email})
```

### 7.5 Deny by default

When security logic fails or is uncertain, the system denies access. A missing permission check must never become an accidental allow. Authorization functions return False on the unknown case, not True.

**Common mistake:** the agent implements authentication (a login exists, a token is checked) and considers security handled, while leaving every resource accessible to every authenticated user. Authentication without per-resource authorization is the most common serious vulnerability in agent-written backends.

### 7.6 Fetch user-supplied URLs safely

When a caller controls a URL the server will fetch (webhook targets, avatar imports, link previews), the server can be steered into its own network. This is server-side request forgery.

Use an allow-list of hosts where the product permits one. Where it does not:

- accept only `https`, and only expected ports
- resolve the host, reject private, loopback, link-local and cloud-metadata addresses, and connect to the address that was checked
- re-check every redirect, or disable redirects
- set a timeout and a maximum response size

Checking the URL string alone is not enough: a public hostname can resolve to a private address, or change between the check and the request.

### 7.7 Authorize fields and functions, not only objects

Object-level checks answer "may this user touch this record?" Two more questions remain:

- **Fields:** may this user read or set *this property*? Bind requests to an explicit schema, never straight onto the model, or a caller can send `{"role": "admin"}` and have it saved.
- **Functions:** may this user call *this operation* at all? Administrative routes need their own check, not an unlisted URL.

```python
# WRONG — mass assignment: the caller chooses which columns to write
user.update(**request.json())

# RIGHT — only the declared, caller-editable fields exist on the request type
class UpdateProfileRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    display_name: str = Field(min_length=1, max_length=100)
```

## Chapter 19: Treat Multi-Tenancy as a Security Boundary

If a system has organizations, workspaces, accounts, tenants, projects, or teams, tenant isolation is a security property, not a convenience. A single missing tenant filter exposes one customer's data to another — one of the most damaging bugs a SaaS backend can have.

Every query and mutation touching tenant-owned data must be tenant-scoped. Multi-tenant systems need: tenant-aware models, tenant-scoped queries, tenant-aware authorization, tenant isolation tests, tenant-safe background jobs, tenant-safe caches, tenant-safe logs, and tenant-safe analytics.

```python
# WRONG — scoped only by id; any tenant can read another tenant's invoice
invoice = db.query(Invoice).filter_by(id=invoice_id).one()

# RIGHT — every tenant-owned read and write carries the tenant
invoice = db.query(Invoice).filter_by(id=invoice_id, org_id=ctx.org_id).one()
```

### 19.1 Make isolation hard to forget

Relying on every developer (and every agent) to remember the tenant filter on every query is fragile. Stronger designs enforce it structurally: a base query that always applies the tenant scope, a session variable plus row-level security in the database, or a repository layer that refuses to query tenant tables without a tenant context.

**Common mistake:** the agent scopes a query by primary key alone, which is globally unique and therefore *looks* safe, while omitting the tenant filter — so any user can read any record by id. Tenant-isolation tests (Chapter 32) are what catch this.

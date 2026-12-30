# Observability and configuration

**Apply:** adding an important path, a sensitive action, a setting, a health check or an alert.  
**Skip:** the change adds no runtime behavior and no setting.  
**See also:** security-tenancy (secrets), personal-data (what not to log), resilience (health and shutdown).

## Rules

- **OPS-01** — Emit structured logs with a request or correlation id on important paths. (§23.1)
- **OPS-02** — **Always.** Keep secrets and private data out of logs, including inside whole requests and exceptions. (§23.2)
- **OPS-03** — Audit sensitive actions: who, what, to what, when. (§23.3)
- **OPS-04** — Propagate trace context across services. *Skip if:* there is one service and no outbound call. (§23.4)
- **OPS-05** — Alert on user impact, not on raw resource use. (§23.5)
- **OPS-06** — Validate configuration at startup and refuse to start when it is wrong. (§24.1)
- **OPS-07** — Never let a development default become the production default. (§24.2)

## Chapter 23: Build Observability Into the Code

A backend system that cannot be observed cannot be operated. Observability is written into the code as it is built, not bolted on after the first incident.

Useful observability includes: structured logs, request IDs, correlation IDs, clear error messages, metrics for important paths, latency tracking, dependency-failure tracking, audit logs for sensitive actions, health checks, and readiness checks.

### 23.1 Structured logs with a correlation id

```python
# RIGHT — structured, queryable, correlated; no sensitive fields
log.info("order.created",
         order_id=order.id, user_id=user.id, amount_cents=order.total,
         request_id=ctx.request_id)
```

A `request_id` (returned to the client in the error body, Chapter 15) lets an operator trace one request across every log line and service it touched.

### 23.2 Logs help without leaking

Passwords, tokens, payment data, private user payloads, and sensitive identifiers do not appear in logs without a specific approved reason. The agent must watch for the indirect leak: logging a whole request, exception, or object that contains a secret field.

### 23.3 Audit sensitive actions

Permission changes, deletions, financial operations, and administrative actions leave a safe, attributable trace: who did what, to what, when. This is both an operational and a security requirement.

**Common mistake:** the agent prints unstructured strings (`print(f"got {x}")`) or nothing at all, leaving a production failure with no breadcrumbs — or logs the entire request object and leaks an auth token into the log store.

### 23.4 Trace across services

A correlation id finds the log lines. A distributed trace shows where the time went. In a system with more than one service, propagate trace context on every outbound call and message, and create spans for database queries, remote calls and jobs. Prefer OpenTelemetry over a vendor-specific API unless the project has already standardized on something else.

Keep metric labels bounded. A user id or raw URL as a label creates a new time series for every value; put those in logs and traces.

### 23.5 Alert on user impact

For important paths, define what good looks like: a service-level indicator, such as the share of checkouts that succeed within two seconds, and an objective for it. Page a person when users are being hurt or soon will be. High CPU with healthy users is a dashboard, not a 3 a.m. page. Every alert names what to check first.

## Chapter 24: Make Configuration Explicit

Backend behavior must not depend on hidden local assumptions. Configuration is explicit, validated, and safe by default.

The code accounts for: database URLs, API keys, service endpoints, feature flags, timeouts, retry policies, logging levels, allowed origins, rate limits, environment modes, queue names, and storage buckets.

### 24.1 Validate configuration at startup; fail fast

```python
# RIGHT — missing/invalid config crashes the service immediately, loudly,
# rather than surfacing as a confusing failure under traffic
class Settings(BaseSettings):
    database_url: str
    payment_api_key: str
    request_timeout_seconds: float = 5.0
    environment: Literal["dev", "staging", "prod"]

settings = Settings()   # raises on startup if a required value is absent
```

This is the no-fallback principle (Chapter 6) applied to config: the service refuses to start mis-configured rather than booting with a guessed default and failing mysteriously later.

### 24.2 Development defaults must not leak into production

The agent must not let a dev convenience — debug mode on, auth disabled, a permissive CORS origin of \*, a default secret — become the production default. Production-affecting settings are required and explicit, never silently defaulted to the unsafe-but-convenient value.

**Common mistake:** reading config with a default that is safe in dev and dangerous in prod (`DEBUG = os.getenv("DEBUG", "true")`), so a forgotten environment variable ships debug mode to production.

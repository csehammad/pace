# Integrations and webhooks

**Apply:** calling a third-party API or SDK, or receiving a webhook.  
**Skip:** no external system is involved.  
**See also:** resilience (sustained failure), jobs-side-effects (processing events), security-tenancy (outbound URLs).

## Rules

- **INT-01** — Put each integration behind an adapter that returns your own types and errors. (§16)
- **INT-02** — Set an explicit timeout on every outbound call. (§16.1)
- **INT-03** — A timeout on a write is an unknown outcome. Send an idempotency key so a retry is safe. (§16)
- **INT-04** — **Always.** Verify a webhook signature against the raw body before trusting anything in it. (§17)
- **INT-05** — Store a webhook durably before acknowledging it, then process it asynchronously and once. (§17)

## Chapter 16: Isolate External Integrations

External APIs fail, change, throttle, time out, and return shapes their docs did not mention. The agent isolates each integration behind a client or adapter so the rest of the system depends on a stable internal interface, not on a third party's wire format.

Integration code defines: request format, response parsing, timeout policy, retry policy (with backoff, only on safe operations), authentication, error mapping into the app's own error types, rate-limit handling, logging, metrics, test doubles, and contract tests where useful.

```python
# RIGHT — the domain depends on PaymentGateway, not on the vendor's JSON
class PaymentGateway(Protocol):
    def charge(self, amount: Money, token: str, idempotency_key: str) -> ChargeResult: ...

class StripeGateway:
    def charge(self, amount, token, idempotency_key):
        try:
            resp = self._client.post(
                "/charges",
                timeout=5,
                headers={"Idempotency-Key": idempotency_key},
                json=...,
            )
        except TimeoutError as e:
            # The charge may have succeeded. The key makes a retry safe.
            raise DependencyError("payment gateway timeout") from e   # mapped to our types
        if resp.status_code == 402:
            raise PaymentDeclined(resp.json()["decline_code"])
        if resp.status_code >= 500:
            raise DependencyError(f"payment gateway returned {resp.status_code}")
        if resp.status_code >= 400:   # we sent a bad request: a bug, not an outage
            raise AppError(f"payment gateway rejected the request: {resp.status_code}")
        return ChargeResult(id=resp.json()["id"])
```

Two payoffs: domain logic never touches raw vendor responses, and tests can substitute a fake gateway without network calls.

### 16.1 Always set timeouts

Every outbound call has an explicit timeout. A call with no timeout can hang forever, exhausting connections and taking the service down. This is among the most common omissions in agent-written integration code.

**Common mistake:** the agent calls the third-party SDK directly from a service or handler, with no timeout, no error mapping, and no seam for testing — so a vendor outage becomes an outage in the agent's system, and the integration cannot be tested without hitting the real API.

## Chapter 17: Verify Webhooks

A webhook endpoint receives external input over the public internet. The payload is not trustworthy until proven otherwise — anyone can POST to a known URL.

Webhook handlers should include: signature verification, timestamp tolerance checks where supported, replay protection, idempotency, event-type validation, safe parsing, structured logging, retry-safe processing, clear error responses, and dead-letter handling where appropriate.

```python
# RIGHT — verify the signature before trusting anything in the body
@router.post("/webhooks/stripe")
async def stripe_webhook(request: Request):
    payload = await request.body()
    sig = request.headers.get("Stripe-Signature", "")
    try:
        event = verify_signature(payload, sig, WEBHOOK_SECRET)  # constant-time compare
    except SignatureError:
        raise HTTPException(400, "invalid signature")
    # Store the event durably before acknowledging it. The unique event id makes a
    # redelivery a no-op, and a crash after this point loses nothing.
    with db.begin():
        store_event_once(event.id, payload, status="pending")
    return {"ok": True}                # acknowledge fast

# A worker claims "pending" events, processes them idempotently (Chapter 13), and
# marks them done in the same transaction as their effects.
```

For anything beyond trivial work, the pattern is: verify, persist, acknowledge, then process asynchronously — so a slow handler does not cause the sender to time out and redeliver.

**Common mistake:** the agent parses and acts on the webhook body without verifying the signature, trusting a payload that anyone could have forged.

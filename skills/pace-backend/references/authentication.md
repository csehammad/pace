# Authentication

**Apply:** touching login, sign-up, passwords, tokens, sessions, account recovery, API keys or service-to-service calls.  
**Skip:** the endpoint uses existing authentication unchanged. Authorization still applies: see security-tenancy.  
**See also:** security-tenancy (authorization), observability-config (secrets in configuration).

## Rules

- **AUTH-01** — **Always.** Use the project's identity provider or a maintained library. Do not invent a scheme. (§42.1)
- **AUTH-02** — **Always.** Hash passwords with a password-hashing function, never a general-purpose hash. (§42.2)
- **AUTH-03** — **Always.** Verify signature, algorithm, issuer, audience and expiry on every token. (§42.3)
- **AUTH-04** — Expire sessions, renew the id at login, and make sessions revocable. (§42.4)
- **AUTH-05** — Rate-limit login and recovery, and do not reveal whether an account exists. (§42.5)
- **AUTH-06** — Give each service its own least-privilege identity. (§42.6)
- **AUTH-07** — Support overlapping keys so rotation causes no downtime. (§42.7)

## Chapter 42: Get Authentication Right

Chapter 7 covers what a caller may do. This chapter covers knowing who the caller is. The two fail differently, and both are needed.

### 42.1 Do not build your own

Use the project's identity provider, or the framework's maintained authentication library. The agent does not design a token format, write a hashing scheme, or invent a login protocol. If the project has no authentication and the change needs it, that is a decision to raise with a human, not one to make quietly.

### 42.2 Store passwords with a password hash

Use a slow, salted, memory-hard function built for passwords. Argon2id is the preferred choice for new systems; scrypt is an alternative, and bcrypt is acceptable in systems that already use it. General-purpose hashes such as MD5 and SHA-256 are fast, which helps the attacker.

Store the parameters with the hash and rehash at login when they become outdated. Use the library's verify function, which compares safely.

### 42.3 Validate the whole token

A signed token is trustworthy only after every check passes: signature, algorithm, issuer, audience and expiry.

```python
# WRONG — decodes without verifying; anyone can write this token
claims = jwt.decode(token, options={"verify_signature": False})

# RIGHT — the server fixes the algorithm and requires the claims it relies on
claims = jwt.decode(
    token,
    signing_key,
    algorithms=["RS256"],          # never taken from the token header
    issuer=settings.token_issuer,
    audience=settings.token_audience,
    options={"require": ["exp", "iss", "aud", "sub"]},
)
```

A valid token proves identity. It does not grant access to a particular record; that check still happens (Chapter 7.2).

### 42.4 Make sessions expire and revocable

- Issue a new session id at login and at any privilege change, to prevent session fixation.
- Expire sessions after inactivity and after an absolute maximum age.
- Revoke sessions on logout, password change, account disablement and suspected compromise.
- Keep self-contained access tokens short-lived, because they are hard to revoke. Rotate refresh tokens, and treat reuse of an old one as theft.
- Browser session cookies are `Secure`, `HttpOnly` and have a deliberate `SameSite` value. Cookie-authenticated writes need CSRF protection.

### 42.5 Protect the login and recovery paths

Rate-limit by account and by source. Return the same response whether or not the account exists, for login, sign-up and password reset. Reset tokens are random, single-use, short-lived, and stored hashed. Require recent authentication before changing an email address, password, or second factor.

### 42.6 Give services identities too

Being on the internal network is not authentication. Each service has its own identity and only the permissions it needs, using short-lived credentials from the platform where possible. Shared, long-lived keys cannot tell you who called and are painful to replace.

### 42.7 Rotate keys without downtime

Rotation is a normal operation, so design for overlap: accept the old and new keys together, sign with the new one, then retire the old one. Identify keys with a key id, chosen from a trusted set, never fetched from a location the token supplies.

**Common mistake:** the agent decodes a token, reads the user id from it, and never checks the audience or expiry. Tests pass, because every token in the tests is a good one.

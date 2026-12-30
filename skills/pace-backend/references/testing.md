# Testing

**Apply:** changing behavior, or adding any code that makes an access decision.  
**Skip:** only comments or documentation change.  
**See also:** agent-discipline (weakened tests), done-checklist.

## Rules

- **TEST-01** — Test observable behavior, not internal calls. (§31.1)
- **TEST-02** — Cover failure paths: invalid input, missing permission, conflict, duplicate, dependency failure. (§31.2)
- **TEST-03** — Test authorization across users, roles and tenants, not with one admin. (§32)
- **TEST-04** — **Always.** Never weaken, skip or delete a test to make it pass. (§4.4, 33.5)

## Chapter 31: Write Tests That Prove Behavior

Backend code ships with tests unless the user explicitly excludes them. Tests verify behavior; they do not decorate the codebase with coverage numbers.

A useful suite includes: unit tests for domain logic, integration tests for persistence, API tests for request/response behavior, authorization tests, validation tests, failure-path tests, migration tests where needed, and contract tests for external integrations.

Tests should cover: ordinary cases, boundary cases, invalid input, missing permissions, dependency failure, duplicate requests, empty states, large inputs, and malformed payloads.

### 31.1 Test behavior, not implementation

```python
# WRONG — asserts on internals; breaks on a harmless refactor, proves nothing
def test_uses_helper():
    svc = TaskService()
    svc.create(...)
    assert svc._build_query.called

# RIGHT — asserts on observable behavior and on the failure paths
def test_create_task_persists_and_returns_it():
    task = service.create(user, title="Ship it", priority="high")
    assert repo.get(task.id).title == "Ship it"

def test_create_task_rejects_blank_title():
    with pytest.raises(ValidationError):
        service.create(user, title="", priority="high")

def test_create_task_forbidden_for_other_project():
    with pytest.raises(Forbidden):
        service.create(other_user, project_id=foreign_project.id, title="Ship it")
```

### 31.2 The failure paths are the point

Happy-path-only tests give false confidence. The tests that catch real bugs are the ones for invalid input, missing permissions, conflicts, duplicates, and dependency failures. The agent treats those as mandatory, not optional extras.

Good tests make refactoring safer. Bad tests lock in implementation details and break on every change. (And see Chapter 4: a test only counts once it has been run and observed passing — and Chapter 33: a test must never be weakened to go green.)

**Common mistake:** the agent writes only happy-path tests, or writes tests that assert on internal calls, or writes tests it never runs — producing a green suite that proves little and obstructs change.

## Chapter 32: Test Authorization Like Core Logic

Authorization defects expose data or grant actions to the wrong user. They are among the highest-severity bugs a backend can have, and they are invisible to functional tests that only use one privileged user.

The agent generates explicit authorization tests for sensitive operations, covering: unauthenticated access, authenticated access without permission, authorized access, access to another user's resource, admin/elevated access, revoked or disabled users, tenant-boundary violations, and stale sessions or tokens where relevant.

```python
def test_user_cannot_read_another_users_document():
    doc = create_document(owner=alice)
    with pytest.raises(Forbidden):
        get_document(doc.id, acting_as=bob)

def test_user_cannot_read_another_tenants_invoice():
    inv = create_invoice(org=acme)
    with pytest.raises((NotFound, Forbidden)):
        get_invoice(inv.id, acting_as=user_of(globex))
```

The backend enforces access control even when the UI already hides the action — and these tests prove it does.

**Common mistake:** the agent tests every feature with a single admin user, so every test passes while every authorization boundary is untested. The cross-user and cross-tenant tests are exactly the ones that catch IDOR and tenant-leak bugs (Chapters 7 and 19).

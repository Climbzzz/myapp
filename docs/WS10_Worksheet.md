# WS10 – Testing, Debugging, and Database Reliability

## Checkpoint 0

### Environment Verification

| Item | Result |
|--------|--------|
| Django Version | 5.2.20 |
| Database | PostgreSQL |
| Docker Services | web, db |
| Migration Status | All migrations applied |
| Git Commit | a91ce64 |

The development environment started successfully using Docker Compose and passed the Django system check.

---

## Checkpoint A

### Test Inventory

The project contains automated tests for:

- Models
- Views
- Services
- Transactions

Test files identified:

- test_models.py
- test_views.py
- test_services.py
- test_transactions.py

These tests help verify application reliability across multiple layers of the project.

---

## Checkpoint B

### Automated Test Results

Command:

```bash
docker compose exec web python manage.py test core
```

Result:

```text
Found 24 tests
Ran 24 tests

OK
```

All automated tests passed successfully.

---

## Checkpoint C

### Reliability Testing

The transaction tests verified that related database updates either complete successfully together or fail together.

Rollback testing confirmed that invalid operations do not leave data in an inconsistent state.

---

## Checkpoint D

### Defect Investigation

While running the transaction tests, an import issue was discovered.

Original code:

```python
from django.db import F
```

The test suite failed because `F` was imported from the wrong module.

Corrected code:

```python
from django.db.models import F
```

An additional missing import for `TestCase` was also identified and corrected.

---

## Checkpoint E

### Root Cause Analysis

The transaction test file used an incorrect Django import statement and was missing a required testing import.

Because of these issues, Django could not load the test module successfully.

---

## Checkpoint F

### Verification After Fix

After correcting the imports, the transaction test suite was executed again.

Result:

```text
Ran 6 tests

OK
```

The full project test suite was then executed successfully.

Result:

```text
Ran 24 tests

OK
```

---

## Checkpoint G

### Database Reliability

Transaction rollback testing demonstrated that failed operations do not permanently modify database records.

Database state remained consistent after rejected operations.

---

# Reflection Questions

## Why is automated testing important?

Automated testing allows developers to verify that application functionality continues to work after changes are made. It helps identify regressions quickly and improves confidence in code quality.

---

## What was the most useful debugging activity?

The most useful debugging activity was investigating the transaction test failures. Reviewing error messages helped identify incorrect imports and validate the repair process.

---

## How did testing improve confidence in the application?

Passing tests confirmed that CRUD functionality, business rules, search features, and transaction logic all behaved as expected.

---

## Why is transaction testing important?

Transaction testing ensures related database operations either succeed together or fail together. This prevents partial updates and protects data integrity.

---

## What evidence showed rollback worked?

Rollback tests verified that invalid operations did not change database state. After failures occurred, records remained unchanged and consistent.

---

## What would you improve next?

Additional integration testing, authentication, and production security settings would improve overall application reliability and readiness for deployment.

---

## Workshop Summary

This workshop focused on testing, debugging, and reliability validation. Automated tests passed successfully, transaction rollback behavior was verified, a defect was identified and corrected, and database reliability was confirmed through testing.
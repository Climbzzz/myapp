# DBAS 3200 — Workshop 10: Testing, Debugging & Database Reliability

**Fall 2026 | Student self-guided workshop**  
**Instructor:** Davis Boudreau  
**Course:** DBAS 3200 — Data-Driven Application Programming  
**Workshop:** WS10  
**Estimated time:** 6–8 hours, plus independent project integration  
**Environment:** VS Code, Python, Django, PostgreSQL, Docker Compose, Git/GitHub  
**Learning outcomes:** LO1, LO2, LO3, LO4, LO5, LO6, LO7, LO8  
**Assessment connection:** Quiz 10; Milestone 3 — Quality Assurance & Deployment Readiness  
**Starting point:** Completed WS06–WS09 application and Milestone 2 evidence

> **Safety and evidence rule:** Work on a development copy and a dedicated test database. Do not test destructive operations against production data. Preserve your submitted Milestone 1 and Milestone 2 Git tags, exported images, and evidence. Create new commits for WS10.

## 1. Overview

### Purpose

A database application is not reliable merely because a demonstration succeeds once. It must behave correctly with valid and invalid data, preserve consistency when a transaction fails, recover predictably from database outages, and produce enough evidence for another developer to reproduce the results. This workshop turns the application developed in WS06–WS09 into a tested, diagnosable system.

### Why this matters

A user can submit invalid data, two requests can compete for the same record, a database can be unavailable, or a future code change can break an existing business rule. Automated tests, controlled debugging, and recovery procedures help prevent these situations from silently corrupting data.

### Objectives

By the end of WS10, you will be able to:

1. Distinguish unit, integration, database, regression, and smoke tests.
2. Run Django's test suite in the Docker Compose environment and explain test-database isolation.
3. Test model validation, application services, CRUD operations, transaction rollback, and permissions.
4. Debug failing tests using tracebacks, logging, breakpoints, and focused database inspection.
5. Simulate a controlled database outage and verify recovery without losing persistent data.
6. Produce a repeatable test-and-recovery runbook for your semester application.
7. Demonstrate project-specific evidence supporting Milestone 3.

## 2. Learning outcomes and alignment

| Official course learning outcome | WS10 evidence |
|---|---|
| LO1 — Implement a Data Access Layer | ORM-backed tests of data access and model behavior |
| LO2 — Create and manage a data connection | Connection diagnostics and controlled outage/recovery |
| LO3 — Use a language-specific programming interface | Django ORM queries and service tests |
| LO4 — Manipulate data within the application | CRUD and validation test cases |
| LO5 — Exercise application-level transactional control | Rollback and commit verification |
| LO6 — Develop professionalism in a project-managed context | Reproducible tests, issue records, Git commits |
| LO7 — Enhance a professional portfolio | Test evidence and documented quality improvements |
| LO8 — Produce professional communication documents | QA report and recovery runbook |

## 3. Prior knowledge and starting-state check

You should already have:

- A Django project with a PostgreSQL service in Docker Compose.
- A working application with at least one model, view, form, and service or business-rule function.
- Completed CRUD, advanced ORM queries, and a transactional multi-step workflow.
- GitHub access and a repository with your milestone history.

From the directory containing `compose.yaml` or `docker-compose.yml`, run:

```bash
docker compose ps
docker compose exec web python manage.py check
docker compose exec web python manage.py showmigrations
```

**Adaptation note:** The examples assume the Django service is called `web`, the PostgreSQL service is called `db`, and the Django app is `myapp`. Replace those names with the names in *your* Compose file. If your web container is not running, use `docker compose run --rm web ...` for management commands.

**Checkpoint 0 — Record:** Compose service names, Django version (`python -m django --version` inside `web`), current Git commit (`git rev-parse --short HEAD`), and the result of `manage.py check`.

## 4. Concepts and theory

### 4.1 A testing vocabulary

| Test type | What it verifies | Example |
|---|---|---|
| Unit | Small logic unit in isolation | A pure title-normalization function |
| Integration | Components working together | A service writing related ORM models |
| Database | Constraints and persisted state | Unique constraint rejects duplicates |
| Regression | Previously working behavior remains correct | An inactive technician still cannot receive a ticket |
| Smoke | Essential functionality starts and responds | Home page responds and database connects |

Django's `TestCase` provides database-backed testing and normally wraps each test in transactions for isolation. `TransactionTestCase` is useful when behavior requires observing real transaction commits or rollback boundaries that `TestCase` would otherwise wrap. A database-backed Django test is not necessarily a pure unit test.

### 4.2 Arrange → Act → Assert

- **Arrange:** Create controlled, known records.
- **Act:** Invoke the view, service, or operation being tested.
- **Assert:** Verify the response, exception, and actual database state.

A meaningful test checks both the intended outcome **and** the absence of unintended changes.

### 4.3 Reliability dimensions

**Correctness** means valid operations work. **Integrity** means rejected or failed operations do not leave partial changes. **Availability** means the system detects failures and resumes when dependencies recover. **Reproducibility** means another person can run the same test with the same documented setup. **Observability** means failures leave useful diagnostics without exposing secrets.

## 5. Guided Activity A — Establish a repeatable test environment

### A1. Inspect your project configuration

```bash
docker compose config --services
docker compose ps
docker compose exec web python manage.py check
```

Confirm the `DATABASES` configuration points to PostgreSQL through the Compose service name, not `localhost` inside the web container. Keep credentials in environment variables or a local `.env` file that is excluded from Git.

### A2. Create a dedicated testing module

Inside your Django app, create the package:

```text
myapp/
  tests/
    __init__.py
    test_models.py
    test_services.py
    test_views.py
```

If your app already contains `myapp/tests.py`, **move its tests into the package and remove or rename `tests.py`** to avoid conflicting test-module discovery.

Create `myapp/tests/test_models.py`:

```python
from django.test import SimpleTestCase


class SanityTests(SimpleTestCase):
    def test_python_string_normalization(self):
        title = "  Database reliability  "
        self.assertEqual(title.strip(), "Database reliability")
```

Run:

```bash
docker compose exec web python manage.py test myapp.tests -v 2
```

**Important:** Django's test runner creates a separate test database for database-backed tests. The configured PostgreSQL user must have sufficient privileges to create it, or an authorized administrator must provision it. **Never** use `--keepdb` as a substitute for checking which database is in use; it preserves a *test* database, not production data. If your environment blocks database creation, ask your instructor before changing privileges.

**Checkpoint A — Record:** Test command, tests discovered, pass/fail count, and whether a test database was created.

## 6. Guided Activity B — Model validation and database constraints

These examples assume your WS06–WS09 app has an `Announcement` model. If your model differs, adapt the field names and constraints rather than copying an incompatible test.

### B1. Test model validation

Example **only if** your `Announcement` model has a required `title` field and `category` foreign key:

```python
# myapp/tests/test_models.py
from django.core.exceptions import ValidationError
from django.test import TestCase
from myapp.models import Announcement, Category


class AnnouncementValidationTests(TestCase):
    def setUp(self):
        # Adapt `name` to the actual required fields in your Category model.
        self.category = Category.objects.create(name="Testing")

    def test_blank_title_rejected_by_model_validation(self):
        item = Announcement(category=self.category, title="")
        with self.assertRaises(ValidationError):
            item.full_clean()
```

If your `Announcement` has other required fields, supply valid values for those fields. If your project does not have these models, write an equivalent test using one of your own entities.

**Key distinction:** `full_clean()` performs model validation. `save()` does **not** automatically call `full_clean()` in standard Django. Database constraints are separate and provide persistence-time protection.

### B2. Test a database constraint

Identify a real `UniqueConstraint`, `CheckConstraint`, `NOT NULL`, or foreign-key constraint in your project. Write a test that attempts a violation. For example, if your schema enforces uniqueness on a category and normalized title, insert one record, then attempt an equivalent duplicate and assert that the database rejects it.

```python
from django.db import IntegrityError, transaction

# Within a TestCase method, after arranging a record that violates
# your project's ACTUAL database uniqueness constraint:
with self.assertRaises(IntegrityError):
    with transaction.atomic():
        # Insert the conflicting record here.
        pass
```

The `pass` above is a **placeholder**, not a complete test. Replace it with an insert that violates a constraint that really exists in your model. The inner `atomic()` block isolates the expected database failure so the outer test transaction remains usable.

**Checkpoint B — Demonstrate:** One passing model-validation test and one passing test of an actual database constraint. Explain why the two protections are complementary.

## 7. Guided Activity C — Test a business service

A service test should call the real function from WS09 rather than duplicating its logic in the test. The following illustrates the **pattern**; change the import, arguments, and models to match your application.

```python
# Example structure; adapt to your existing service API.
from django.core.exceptions import ValidationError
from django.test import TestCase

# from myapp.services import create_announcement


class ServiceContractTests(TestCase):
    def test_rejected_operation_preserves_row_count(self):
        # Arrange: create the necessary related records.
        # before = Announcement.objects.count()
        # Act: call your service with a known-invalid input.
        # with self.assertRaises(ValidationError):
        #     create_announcement(...)
        # Assert: no extra row was saved.
        # self.assertEqual(Announcement.objects.count(), before)
        self.assertTrue(True)  # Replace with real assertions before submission.
```

**Do not submit the illustrative placeholder as your completed test.** Your actual test must create records, invoke the existing service, and assert the expected persisted state. A passing `assertTrue(True)` is not evidence of application correctness.

Write at least these three real tests for one service:

1. Valid input creates or updates the expected record(s).
2. Invalid input raises the documented exception and makes no change.
3. A business-rule violation (such as an inactive assignee, insufficient inventory, or duplicate reservation) is rejected.

**Checkpoint C — Record:** Test names, rule being enforced, and before/after database assertions.

## 8. Guided Activity D — Verify transaction rollback

Use the transactional operation built in WS08. Your test must prove that a failure **after an initial write** does not persist that first write.

### D1. A complete, standalone transaction example

This example uses Django's existing `User` model so it can run without changing your semester application's schema:

```python
# myapp/tests/test_transactions.py
from django.contrib.auth import get_user_model
from django.db import transaction
from django.test import TestCase


class AtomicRollbackTests(TestCase):
    def test_exception_rolls_back_both_user_creations(self):
        User = get_user_model()
        first = "ws10_first_example"
        second = "ws10_second_example"

        with self.assertRaises(ValueError):
            with transaction.atomic():
                User.objects.create_user(username=first, password="test-only-password")
                User.objects.create_user(username=second, password="test-only-password")
                raise ValueError("Simulated workflow failure")

        self.assertFalse(User.objects.filter(username=first).exists())
        self.assertFalse(User.objects.filter(username=second).exists())
```

This test demonstrates rollback mechanics, **not** your final project-specific Milestone 3 evidence. For your own application, adapt the pattern to two related changes in a real business workflow and assert that **all** relevant state remains unchanged after failure.

### D2. Verify a successful commit path

Add a companion test that invokes the real service with valid input and checks all expected rows and field values. Note that `TestCase` itself wraps tests in transactions; to prove behavior that depends on a transaction actually committing (for example, `transaction.on_commit()` callbacks), use `TransactionTestCase` and document why.

### D3. Handle `IntegrityError` safely

Avoid catching a database error and continuing to issue queries **inside the same broken `atomic()` block**. Catch the exception outside the block or use a nested atomic savepoint:

```python
from django.db import IntegrityError, transaction

try:
    with transaction.atomic():
        # A database write that may violate a constraint.
        perform_database_write()
except IntegrityError:
    # Transaction has exited; handle the expected failure here.
    handle_expected_failure()
```

The functions in this final snippet are illustrative placeholders; use your own real service calls.

**Checkpoint D — Demonstrate:** A rollback test, a successful workflow test, and a brief explanation of the transaction boundary.

## 9. Guided Activity E — Test views, permissions, and HTTP responses

Django's test client simulates requests without launching a separate browser. Create a smoke test using a URL that exists in your application:

```python
# myapp/tests/test_views.py
from django.test import TestCase
from django.urls import reverse


class HomeViewTests(TestCase):
    def test_home_page_returns_success(self):
        # Replace `home` with your actual URL name.
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
```

If the page requires login, create a test user and authenticate using `self.client.force_login(user)` before the request. If the page redirects by design, assert the documented redirect rather than forcing `200`.

Add two project-specific cases:

- A valid POST produces the expected redirect or response **and** the intended database change.
- An invalid or unauthorized POST is rejected and **does not** alter the database.

Do not rely on hiding a button as a security control. Check authorization in the server-side view or service.

**Checkpoint E — Record:** URL, request method, expected response code, and relevant database assertions.

## 10. Guided Activity F — Debug a controlled failure

### F1. Run one test at a time

```bash
docker compose exec web python manage.py test myapp.tests.test_transactions -v 2
```

To inspect a test failure, read the first relevant exception and traceback location. Distinguish between an assertion failure (behavior differs from expectation), a validation error (input rejected), an integrity error (database rule violated), and an operational error (connection unavailable).

### F2. Use focused logging

In your service module:

```python
import logging

logger = logging.getLogger(__name__)


def log_workflow_attempt(record_id):
    logger.info("Processing workflow for record_id=%s", record_id)
```

Configure logging through your Django settings as appropriate. Log IDs, operation names, and exception types, **not** passwords, connection strings, personal data, or secrets.

### F3. Debugger exercise

1. Open the service function used in your transaction workflow.
2. Set a breakpoint at the business-rule check.
3. Run a reproducible request or test under a VS Code debugger configuration that attaches to the correct Python process.
4. Inspect the input, relevant queryset, and decision branch.
5. Record what you expected and what actually occurred.
6. Correct the issue and rerun the full relevant test module.

**Checkpoint F — Submit:** One defect report containing symptom, reproduction steps, root cause, fix, and regression-test evidence. You may introduce and then repair a deliberate defect on a separate branch if your application currently has no known issue.

## 11. Guided Activity G — Database outage and recovery drill

**Perform this activity only in your isolated local development environment.** Confirm the service names first. Do not run `docker compose down -v`, `docker volume rm`, or destructive database commands.

### G1. Establish baseline

```bash
docker compose ps
docker compose exec web python manage.py check --database default
docker compose exec web python manage.py migrate --check
```

Create a uniquely identifiable *development-only* record using your application's normal interface. Record its primary key and a non-sensitive identifying field.

### G2. Simulate a dependency outage

```bash
docker compose stop db
```

Attempt an operation that actually requires the database (for example, a Django ORM query or a page that fetches records). Record the exception type and the user-facing behavior. `manage.py check` alone is **not** a reliable connectivity test, so use a real query.

### G3. Recover the service

```bash
docker compose start db
docker compose ps
docker compose exec web python manage.py shell -c "from django.db import connection; connection.ensure_connection(); print('Database connection OK')"
```

If the database is still starting, wait for its readiness/health check before retrying. Verify the development record from G1 still exists. If the web application holds stale connections, restart **only the web service** after PostgreSQL becomes healthy:

```bash
docker compose restart web
```

### G4. Interpret the result

Stopping a PostgreSQL container should not remove data stored on a correctly configured persistent volume. This drill is not a substitute for a tested backup-and-restore procedure. Document the distinction between **service recovery**, **data persistence**, and **backup recovery**.

**Checkpoint G — Record:** Baseline query, outage symptoms, recovery command, successful post-recovery query, and persistence verification.

## 12. Guided Activity H — Create a repeatable QA runbook

Create `docs/qa-runbook.md` in your repository. Include:

1. Project and environment prerequisites.
2. Compose service names and startup commands.
3. How to verify configuration and database connectivity.
4. Exact command to run the full test suite.
5. Exact command to run one failing test.
6. How to read logs and tracebacks without exposing secrets.
7. Controlled database restart and persistence-verification procedure.
8. Known limitations, unresolved issues, and recovery escalation steps.

Example commands to document:

```bash
docker compose up -d
docker compose ps
docker compose exec web python manage.py check
docker compose exec web python manage.py test myapp.tests -v 2
docker compose logs --tail=100 web
docker compose logs --tail=100 db
```

**Checkpoint H — Demonstrate:** A peer or instructor can follow your runbook without guessing project-specific service names or commands.

## 13. Independent challenge — Semester application

Extend your existing semester project; **do not replace it with the generic sample tests**. Your WS10 project evidence must include:

- **At least eight meaningful automated tests**, spanning: valid CRUD, invalid input, a business rule, advanced ORM result, successful multi-record workflow, transaction rollback, authorization, and a smoke test. Tests can cover multiple categories, but document the coverage matrix.
- At least **two assertions that explicitly verify database state remains unchanged** after rejected or failed operations.
- At least **one deliberate defect** identified and fixed, with a regression test.
- A controlled database outage/recovery record and persistence check.
- A `docs/qa-runbook.md` that works for your Compose configuration.
- A short QA summary identifying residual risks and next steps for Milestone 3.

**Suggested coverage matrix:**

| Test name | Type | Expected result | Database state assertion | Result |
|---|---|---|---|---|
| `test_create_valid_record` | Integration | Record created | New row exists | Pass/Fail |
| `test_reject_invalid_input` | Validation | Request rejected | Count unchanged | Pass/Fail |
| `test_service_rolls_back` | Transaction | Failure raised | Both writes absent | Pass/Fail |
| `test_unauthorized_post` | Security | Request denied | Count unchanged | Pass/Fail |

Add at least four more real project-specific rows. Use descriptive test names and stable fixture data.

## 14. Verification checklist

- [ ] Docker Compose services start and are healthy.
- [ ] `manage.py check` completes without unexpected errors.
- [ ] Database-backed tests use a separate test database.
- [ ] At least eight meaningful project tests run and pass.
- [ ] Valid CRUD and advanced ORM queries are covered.
- [ ] Invalid inputs and unauthorized requests are rejected.
- [ ] Transaction success and rollback paths are verified.
- [ ] At least two tests assert unchanged database state after failure.
- [ ] A defect has been reproduced, corrected, and regression-tested.
- [ ] Database outage and recovery drill is documented.
- [ ] Data persistence is verified after service recovery.
- [ ] QA runbook is accurate and reproducible.
- [ ] Earlier milestone tags and exported images are preserved.
- [ ] New WS10 work is committed and pushed to GitHub.

## 15. Troubleshooting reference

| Symptom | Likely cause | Investigation |
|---|---|---|
| `permission denied to create database` | PostgreSQL role lacks test database privileges | Confirm configured role and ask instructor for approved test DB setup |
| `ModuleNotFoundError` for tests | Incorrect package layout or conflicting `tests.py` | Check `__init__.py`, imports, and duplicate module names |
| `NoReverseMatch` | URL name or namespace differs | Inspect your `urls.py` and update `reverse(...)` |
| `IntegrityError` leaves queries unusable | Query attempted inside failed atomic block | Catch outside the atomic block or use nested savepoint |
| `OperationalError` during outage | PostgreSQL unavailable or not ready | Inspect `docker compose ps` and database logs |
| Test passes alone but fails in suite | Shared state, ordering dependency, or fixture issue | Remove assumptions about test order and isolate data |
| Test passes but no business rule is checked | Placeholder or weak assertion | Assert actual service result and persisted state |
| Container restart appears to lose data | Wrong volume/mount or ephemeral storage | Inspect Compose volume configuration; do not delete volumes |

## 16. Reflection and professional practice

Answer in your worksheet:

1. What is the difference between a passing smoke test and evidence of transactional correctness?
2. Why must a failed operation be checked for **unchanged database state**?
3. Which project rule is enforced by model validation, which by the service, and which by the database?
4. What did your deliberate defect reveal about your testing strategy?
5. What does a container restart demonstrate, and what does it **not** prove about backups?
6. Which remaining reliability risk should be addressed before deployment?

## 17. Worksheet — WS10

Create `docs/WS10_Worksheet.md` and complete all fields below:

| Item | Student response/evidence |
|---|---|
| Repository and branch | |
| Starting commit SHA | |
| Compose service names | |
| Django version | |
| Check/migration status | |
| Test command and test database | |
| Eight-test coverage matrix link | |
| Two unchanged-state assertions | |
| Transaction rollback test result | |
| Defect reproduction and fix | |
| Database outage observation | |
| Recovery and persistence evidence | |
| QA runbook path | |
| Remaining risks | |
| Final commit SHA and GitHub URL | |

Include concise code excerpts, test output, and screenshots where they genuinely add evidence. Never paste passwords or `.env` contents into the worksheet.

## 18. Deliverables and Brightspace submission

**In class:** Complete guided checkpoints, maintain the worksheet, and participate in the instructor-facilitated review.  
**If absent:** Submit the completed worksheet through Brightspace according to the instructor's instructions.  
**All students:** Commit and push code, tests, runbook, and worksheet to the appropriate GitHub repository. Provide the repository URL and commit SHA as evidence.

Recommended repository structure:

```text
myapp/tests/
  __init__.py
  test_models.py
  test_services.py
  test_transactions.py
  test_views.py
docs/
  WS10_Worksheet.md
  qa-runbook.md
  qa-summary.md
```

Suggested Git commands:

```bash
git status
git add myapp/tests docs/WS10_Worksheet.md docs/qa-runbook.md docs/qa-summary.md
git commit -m "WS10: add application QA tests and recovery runbook"
git push
```

Do not commit secrets, credentials, virtual environments, or database volumes. The workshop is a learning activity; the formal project quality assessment is **Milestone 3**, which will be specified separately.

## 19. Workshop evaluation guide — A / P / T / F / R

| Level | Evidence |
|---|---|
| **A — Advanced** | Reproducible test suite, thorough failure-state assertions, clear root-cause analysis, robust recovery runbook, insightful improvements |
| **P — Proficient** | Required tests pass, rollback and recovery verified, worksheet and Git evidence complete |
| **T — Transitioning** | Most tasks completed but tests or recovery evidence need correction |
| **F — Foundational** | Partial implementation; substantial instructor support needed to verify core outcomes |
| **R — Revisit** | Missing or nonfunctional evidence; repeat key activities before proceeding |

## 20. Exit evidence — Demonstrate, Explain, Improve

**Demonstrate:** Run your complete test suite, show a successful transaction, a rolled-back transaction, and recovery of the development database after a controlled outage.

**Explain:** Describe why each assertion matters, how test-database isolation works, and which database state must remain unchanged on failure.

**Improve:** Identify one concrete reliability improvement for your semester application and commit the change with its regression test.

---

**Next:** Quiz 10 — Testing, Debugging & Database Reliability; then Milestone 3 — Quality Assurance & Deployment Readiness.

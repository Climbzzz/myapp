# DBAS 3200 — Data-Driven Application Programming

# Workshop 08 — Transactions & Data Integrity

**Fall 2026 | Student Self-Guided Tutorial & Applied Workshop**

## Workshop Details

| Field | Details |
|---|---|
| Course | DBAS 3200 — Data-Driven Application Programming |
| Workshop | WS08 — Transactions & Data Integrity |
| Instructor | Davis Boudreau |
| Suggested duration | 6–8 hours (guided activities, independent project application, worksheet and verification) |
| Environment | VS Code, Python, Django, PostgreSQL, Docker Compose, Git/GitHub |
| Starting point | Existing `myapp` environment and the data operations developed in WS03–WS07 |
| Learning mode | Self-guided tutorial → predict → implement → test → debug → reflect |
| Primary course learning outcomes | LO4 — Manipulate data within the application; LO5 — Exercise application-level transactional control |
| Supporting course learning outcomes | LO1 — Data access layer; LO2 — Database connection; LO3 — Programming interface; LO6 — Professional project delivery; LO8 — Professional communication |
| Assessment alignment | Workshop/activity evidence; preparation for Milestone 2; Quiz 08 — Transactions & Data Integrity |
| Submission | Commit and push code to GitHub; complete the WS08 worksheet; follow the Brightspace submission instructions in the course workplan |

> **Important project rule:** Keep the Milestone 1 Git tag and previously submitted exported image unchanged. Do not replace or rewrite them. Continue development on your active branch. This workshop does **not** require a new Docker image submission unless your course workplan explicitly assigns one.

---

## 1. Overview

### Purpose

In WS06, you created and modified database records. In WS07, you queried and analysed those records. In WS08, you will learn how to ensure **multiple related database changes succeed together or fail together**.

A real application may need to create a registration and reduce available capacity, transfer an allocation between records, or record an order and update inventory. If the second change fails after the first succeeds, the database may contain an incomplete business operation. A **database transaction** helps prevent that outcome.

### Why this matters

- **Correctness:** The application must not leave partial business operations in the database.
- **Integrity:** Constraints and validation protect business rules and relationships.
- **Reliability:** A failure must produce a predictable outcome that can be tested.
- **Professionalism:** A developer must be able to explain and demonstrate transaction boundaries and recovery behaviour.

### Guiding question

**How can an application make several database changes while guaranteeing that either the entire operation is saved or none of it is?**

### Learning objectives

By the end of this workshop, you should be able to:

1. Explain atomicity, consistency, isolation and durability (ACID) in the context of PostgreSQL and Django.
2. Identify operations that require a transaction rather than independent writes.
3. Implement an application-level transaction using `django.db.transaction.atomic()`.
4. Demonstrate a rollback when an exception interrupts a multi-step operation.
5. Distinguish form/model validation from database-enforced integrity constraints.
6. Use `F()` expressions and, where appropriate, `select_for_update()` to reason about concurrent updates.
7. Write automated tests that verify success, rollback and invalid input.
8. Apply a meaningful transaction to your own semester application and document the business rule it protects.

### Official learning outcome connection

- **LO4:** Manipulate data within the application.
- **LO5:** Exercise application level transactional control by committing application-originated change in data sets at timings appropriate to the scenario.

---

## 2. Prerequisite Knowledge Check

Before starting, confirm you can:

- Start your existing Django and PostgreSQL services with Docker Compose.
- Use Django models and migrations to define database tables and relationships.
- Create, read, update and delete records with the ORM.
- Run management commands and Django automated tests.
- Explain what a foreign key and a database constraint protect.
- Use Git to commit and push your work.

**Worksheet — Prior knowledge:** Answer these before reading further:

1. If an operation inserts an order but fails to reduce inventory, what problem could occur?
2. What is the difference between validating user input and enforcing a database constraint?
3. What evidence would convince you that a failed operation left **no** partial changes?

### Starting-state verification

From your existing project directory:

```bash
docker compose up -d --build
docker compose ps
docker compose exec web python manage.py check
docker compose exec web python manage.py showmigrations
```

If you use a different Compose service name, substitute it for `web`. Resolve unexpected service failures or pending migrations before beginning.

**Do not run `docker compose down -v`.** Removing named volumes can destroy the PostgreSQL data used in previous workshops.

**Checkpoint 0:** Record the service state, the result of Django's system check and the Git branch name in your worksheet.

---

## 3. Concepts & Theory

### 3.1 What is a transaction?

A transaction is a logical unit of database work. Instead of treating every write as a separate completed operation, a transaction groups related writes under one success/failure boundary.

**Example — transferring one reserved place:**

1. Confirm that a source category has at least one reserved place.
2. Subtract one reserved place from the source.
3. Add one reserved place to the destination.
4. Record a transfer history entry.
5. Commit **all** changes together.

If step 4 fails, steps 2 and 3 should not remain committed.

### 3.2 ACID properties

| Property | Meaning | Example |
|---|---|---|
| **Atomicity** | All changes in the transaction succeed, or all are rolled back | A failed transfer does not change either balance |
| **Consistency** | The transaction preserves enforced database rules | A check constraint prevents a negative allocation |
| **Isolation** | Concurrent transactions interact according to the database isolation level | Concurrent updates must not silently violate a business rule |
| **Durability** | Once committed, a transaction's changes survive subsequent normal failures according to the database's durability guarantees | A completed transfer remains saved |

> ACID does **not** mean that any application code is automatically correct. The developer still must define valid business rules, choose transaction boundaries and handle concurrency appropriately.

### 3.3 Django's default autocommit behaviour

Django normally runs in **autocommit mode**: individual ORM writes are committed unless they are inside an active transaction. If an application performs two independent writes and the second fails, the first may already be committed.

Use `transaction.atomic()` to create an explicit boundary for a related unit of work:

```python
from django.db import transaction

with transaction.atomic():
    # Related database changes happen here.
    # If an exception escapes, the transaction is rolled back.
    pass
```

A transaction commits when the **outermost** atomic block exits successfully. An exception escaping an atomic block triggers rollback of that block; nested blocks normally use savepoints.

### 3.4 Validation and constraints are different layers

- **Form or serializer validation:** Helps users correct input before saving.
- **Model `full_clean()`:** Performs model validation when called; Django's `save()` does not call it automatically.
- **Database constraints:** Enforced by PostgreSQL even if a write bypasses a form.
- **Transaction:** Groups the changes into one commit/rollback boundary.

These layers complement rather than replace one another.

### 3.5 Handling errors safely

A database error inside `atomic()` can leave the transaction unusable until rollback. **Do not catch `IntegrityError` inside the same active atomic block and then continue issuing queries in that block.** Catch it **outside** the block, or isolate a risky operation in a nested atomic block when appropriate.

```python
from django.db import IntegrityError, transaction

try:
    with transaction.atomic():
        perform_database_changes()
except IntegrityError:
    # The atomic block has exited and rolled back.
    handle_failure()
```

Use application-specific exceptions for business rule failures; do not expose raw database error messages to end users.

---

## 4. Guided Activity A — Create a Transaction Practice Model

**What:** Build a small allocation-transfer scenario alongside your existing application.

**Why:** The reference scenario has clear before/after counts and a predictable rollback result. You will later adapt the technique to your own semester project.

**Important:** The following examples assume the Django app is named `core`, as in WS07. If your app has another name, adapt the paths and commands. Do not replace or delete your existing `Announcement` and `Category` models.

### A1. Add two models to `core/models.py`

Append the following to your existing models file:

```python
from django.db import models
from django.db.models import Q


class AllocationPool(models.Model):
    name = models.CharField(max_length=80, unique=True)
    available = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.name}: {self.available}"


class AllocationTransfer(models.Model):
    source = models.ForeignKey(
        AllocationPool, on_delete=models.PROTECT, related_name="outgoing_transfers"
    )
    destination = models.ForeignKey(
        AllocationPool, on_delete=models.PROTECT, related_name="incoming_transfers"
    )
    quantity = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(quantity__gt=0),
                name="ws08_transfer_positive_quantity",
            ),
            models.CheckConstraint(
                condition=~Q(source=models.F("destination")),
                name="ws08_transfer_distinct_pools",
            ),
        ]
```

`PositiveIntegerField` prevents negative values in PostgreSQL, but permits zero; the explicit transfer constraint requires quantity greater than zero. The distinct-pool constraint prevents a transfer to the same pool.

> **Django version note:** The `condition=` argument shown here is supported in current Django versions. On older Django versions that use `check=`, adapt the syntax after confirming the installed version. Do not change dependencies blindly.

### A2. Create and apply migrations

```bash
docker compose exec web python manage.py makemigrations core
docker compose exec web python manage.py migrate
docker compose exec web python manage.py check
```

Inspect the generated migration and record the new tables and constraints. Never manually edit a migration merely to force it to run.

### A3. Create known test data

Open the Django shell:

```bash
docker compose exec web python manage.py shell
```

Run:

```python
from core.models import AllocationPool, AllocationTransfer

source, _ = AllocationPool.objects.get_or_create(
    name="WS08 Source", defaults={"available": 10}
)
destination, _ = AllocationPool.objects.get_or_create(
    name="WS08 Destination", defaults={"available": 2}
)

print(source.name, source.available)
print(destination.name, destination.available)
```

If these pools already existed, `get_or_create()` preserves their current values. **For a fresh, predictable classroom demonstration only**, reset their counts and remove any previous WS08 transfer history using the following code; do not apply this reset to your semester-project data:

```python
AllocationTransfer.objects.filter(
    source__name="WS08 Source", destination__name="WS08 Destination"
).delete()
AllocationPool.objects.filter(name="WS08 Source").update(available=10)
AllocationPool.objects.filter(name="WS08 Destination").update(available=2)
```

**Checkpoint A:** Record the source count, destination count and total (`12`) before any transfer. Explain why a controlled starting state makes testing easier.

---

## 5. Guided Activity B — Observe a Partial Update Without a Transaction

**What:** Deliberately create a failure between two writes in the isolated WS08 practice dataset.

**Why:** You need to see the problem before implementing the solution.

> **Safety:** Run this activity only on the `WS08 Source` and `WS08 Destination` practice records. Do not perform intentional failures against real users' data or your submitted milestone evidence.

From the Django shell:

```python
from core.models import AllocationPool

source = AllocationPool.objects.get(name="WS08 Source")
destination = AllocationPool.objects.get(name="WS08 Destination")

print("Before:", source.available, destination.available)

try:
    source.available -= 3
    source.save(update_fields=["available"])
    raise RuntimeError("Simulated failure before destination update")
    destination.available += 3
    destination.save(update_fields=["available"])
except RuntimeError as exc:
    print("Operation failed:", exc)

source.refresh_from_db()
destination.refresh_from_db()
print("After:", source.available, destination.available)
```

With a starting state of `10` and `2`, the source becomes `7` while the destination remains `2`. The total becomes `9`: three places have been lost from the business operation.

**Checkpoint B:** Record the observed values and explain exactly which write committed. Why does catching the Python exception not automatically reverse the first database write?

### Restore the practice dataset

```python
AllocationPool.objects.filter(name="WS08 Source").update(available=10)
AllocationPool.objects.filter(name="WS08 Destination").update(available=2)
```

Verify the total is again `12` before continuing.

---

## 6. Guided Activity C — Implement an Atomic Transfer Service

**What:** Implement a reusable service that transfers a quantity between two pools.

**Why:** Business rules belong in a clearly testable application operation rather than being scattered across templates and views.

Create `core/services.py` (or add to it if it already exists):

```python
from django.db import transaction
from django.db.models import F

from .models import AllocationPool, AllocationTransfer


class TransferError(ValueError):
    """The requested allocation transfer violates a business rule."""


def transfer_allocation(source_id: int, destination_id: int, quantity: int):
    if type(quantity) is not int or quantity <= 0:
        raise TransferError("Quantity must be a positive integer.")
    if source_id == destination_id:
        raise TransferError("Source and destination must differ.")

    with transaction.atomic():
        # Lock both rows in a consistent order to reduce deadlock risk.
        pools = {
            pool.pk: pool
            for pool in AllocationPool.objects.select_for_update()
            .filter(pk__in=[source_id, destination_id])
            .order_by("pk")
        }

        if len(pools) != 2:
            raise TransferError("Both allocation pools must exist.")

        source = pools[source_id]
        destination = pools[destination_id]

        if source.available < quantity:
            raise TransferError("Insufficient available allocation.")

        AllocationPool.objects.filter(pk=source_id).update(
            available=F("available") - quantity
        )
        AllocationPool.objects.filter(pk=destination_id).update(
            available=F("available") + quantity
        )

        transfer = AllocationTransfer.objects.create(
            source_id=source_id,
            destination_id=destination_id,
            quantity=quantity,
        )

    return transfer
```

### C1. Understand the design

- `transaction.atomic()` groups both count changes and the history insert.
- `select_for_update()` locks selected PostgreSQL rows until the transaction ends.
- Ordering the locks by primary key provides a consistent lock order when this service is used concurrently.
- The available-count check happens **after acquiring the locks**.
- `F()` expressions perform updates using database-side values.
- A `TransferError` escaping the block rolls back changes made inside it.

**Important concurrency qualification:** `select_for_update()` works on PostgreSQL inside a transaction. Its behaviour is not equivalent across all database engines, particularly SQLite. Do not use SQLite results to claim that PostgreSQL row locking has been tested.

### C2. Test a successful transfer

From the Django shell:

```python
from core.models import AllocationPool, AllocationTransfer
from core.services import transfer_allocation

source = AllocationPool.objects.get(name="WS08 Source")
destination = AllocationPool.objects.get(name="WS08 Destination")

transfer = transfer_allocation(source.pk, destination.pk, 3)
source.refresh_from_db()
destination.refresh_from_db()

print("Transfer ID:", transfer.pk)
print("After:", source.available, destination.available)
print("Total:", source.available + destination.available)
```

With the reset state of `10` and `2`, expect `7`, `5`, and total `12`.

**Checkpoint C:** Record the transfer ID and counts. Identify the line that defines the transaction boundary and the point at which the changes commit.

---

## 7. Guided Activity D — Prove Rollback Works

**What:** Force a failure **after** updating the source and destination but **before** creating a valid transfer history record.

**Why:** A transaction must protect against a failure in the middle of the operation, not merely reject bad input before any write.

Create `core/tests/test_ws08_transactions.py` (ensure `core/tests/__init__.py` exists):

```python
from django.db import transaction
from django.test import TestCase
from django.db.models import F

from core.models import AllocationPool, AllocationTransfer
from core.services import TransferError, transfer_allocation


class AllocationTransferTests(TestCase):
    def setUp(self):
        self.source = AllocationPool.objects.create(name="Test Source", available=10)
        self.destination = AllocationPool.objects.create(name="Test Destination", available=2)

    def assert_balances(self, source_expected, destination_expected):
        self.source.refresh_from_db()
        self.destination.refresh_from_db()
        self.assertEqual(self.source.available, source_expected)
        self.assertEqual(self.destination.available, destination_expected)

    def test_success_commits_all_three_changes(self):
        transfer = transfer_allocation(self.source.pk, self.destination.pk, 3)
        self.assert_balances(7, 5)
        self.assertEqual(AllocationTransfer.objects.count(), 1)
        self.assertEqual(transfer.quantity, 3)

    def test_insufficient_allocation_changes_nothing(self):
        with self.assertRaises(TransferError):
            transfer_allocation(self.source.pk, self.destination.pk, 11)
        self.assert_balances(10, 2)
        self.assertEqual(AllocationTransfer.objects.count(), 0)

    def test_same_pool_is_rejected(self):
        with self.assertRaises(TransferError):
            transfer_allocation(self.source.pk, self.source.pk, 1)
        self.assert_balances(10, 2)

    def test_failure_after_writes_rolls_back_both_updates(self):
        with self.assertRaises(RuntimeError):
            with transaction.atomic():
                AllocationPool.objects.filter(pk=self.source.pk).update(
                    available=F("available") - 3
                )
                AllocationPool.objects.filter(pk=self.destination.pk).update(
                    available=F("available") + 3
                )
                raise RuntimeError("Simulated failure before history insert")

        self.assert_balances(10, 2)
        self.assertEqual(AllocationTransfer.objects.count(), 0)
```

> These tests use Django's isolated test database and **do not** delete your regular development records. Django `TestCase` wraps tests in transactions. It is appropriate for verifying rollback of an inner atomic block, but **not sufficient to prove actual concurrent row locking**. That requires a separate concurrency test with distinct database connections (usually using `TransactionTestCase`) against PostgreSQL.

Run:

```bash
docker compose exec web python manage.py test core.tests.test_ws08_transactions -v 2
```

**Checkpoint D:** Capture the passing test output. Explain why the last test proves more than a test that merely rejects a negative quantity.

### Optional extension — force a database constraint failure

In a controlled automated test, attempt to create an `AllocationTransfer` with quantity `0` inside an `atomic()` block and catch `IntegrityError` **outside** that block. Verify that no transfer row was created. Keep this experiment inside the isolated test database.

---

## 8. Guided Activity E — Database Constraints & Concurrency

### E1. Compare validation layers

| Scenario | Recommended protection |
|---|---|
| User enters a nonnumeric quantity | Form validation |
| Quantity is zero or negative | Service validation **and** database check constraint for transfer records |
| Source and destination are identical | Service validation **and** database check constraint |
| Source has insufficient allocation | Locked read and business-rule check inside transaction |
| Two users transfer simultaneously | Appropriate transaction isolation and row locking; verify with concurrency tests |
| Transfer history insert fails | Atomic rollback of all related writes |

**Checkpoint E1:** Choose two protections above and explain why implementing only one layer could leave a gap.

### E2. Predict a concurrency failure

Suppose two requests both read `available = 5` and each attempts to transfer `4` units. If they check the value before obtaining a lock, each might independently conclude that enough allocation exists.

**Predict:** What incorrect outcomes might occur if both requests update the same record without coordinating their writes? How does acquiring a row lock before checking availability help?

### E3. Optional advanced investigation

Research in your installed Django/PostgreSQL environment how `select_for_update()` behaves with two simultaneous database connections. For a valid demonstration, use **separate connections** and PostgreSQL, not two calls sharing the same connection. Record the isolation level and what happens when the second transaction tries to lock the same row.

Do not run this experiment against a production database. A correct explanation of the expected behaviour is sufficient for the core workshop; live concurrency testing is an extension.

---

## 9. Independent Semester-Project Challenge — Apply a Real Transaction

**What:** Identify and implement one multi-step operation in **your own** semester application that requires transactional integrity.

### Example project scenarios

| Application domain | Multi-step transaction |
|---|---|
| Event registration | Create registration and decrement available seats |
| Equipment lending | Record checkout and update equipment availability |
| Inventory | Create stock movement and adjust two location balances |
| Service requests | Reassign a ticket and record assignment history |
| Booking | Reserve a resource and record the booking audit event |

**Do not invent unrelated features solely to satisfy the exercise.** Choose a meaningful operation from the scope of your existing Milestone 1 design.

### Required independent tasks

1. **Identify the business rule:** Write one sentence describing what must always remain true.
2. **Define the transaction boundary:** Identify which writes must commit or roll back together.
3. **Implement the operation:** Use `transaction.atomic()` around the complete unit of work.
4. **Protect invalid requests:** Add suitable validation and, where feasible, database constraints.
5. **Consider concurrency:** Explain whether multiple requests could update the same records and how you address that risk.
6. **Prove success:** Write an automated test that verifies all expected writes.
7. **Prove failure:** Write an automated test that forces a failure **after at least one write** and confirms rollback.
8. **Document the result:** Record before/after values, test output, and the business value of the operation.

### Acceptance criteria

- [ ] The operation updates at least **two related pieces of persisted data** as one logical unit.
- [ ] All related writes are within the same transaction boundary.
- [ ] Invalid input is rejected without partial database changes.
- [ ] A forced mid-operation failure rolls back earlier writes.
- [ ] The relevant database constraints and business rules are documented.
- [ ] Automated tests pass in the Dockerized PostgreSQL environment.
- [ ] The GitHub repository contains code, tests, and a short explanation of the transaction.

**Checkpoint F:** Provide a link or file path to the project-specific service/function and its tests. Explain how this prepares your application for Milestone 2.

---

## 10. Debugging & Troubleshooting Guide

| Symptom | Likely issue | Investigation |
|---|---|---|
| `no such table` / relation missing | Migration not applied | Inspect `showmigrations`, migration files and active database |
| `IntegrityError` on a transfer | Database constraint violation | Inspect quantity, source/destination and relevant constraint; handle outside `atomic()` |
| `TransactionManagementError` after a database error | Continued querying in a broken transaction | Move error handling outside the failed atomic block |
| Available count unexpectedly negative | Business rule checked outside the lock or missing | Inspect transaction boundary, locking and validation |
| Transfer count changes but balance does not | Related writes not all included or stale model instance | Check service logic and call `refresh_from_db()` |
| Tests unexpectedly affect development data | Tests were run manually against the wrong database | Use Django's test runner and verify test configuration |
| `select_for_update()` fails outside transaction | Locking query evaluated without an active transaction | Ensure evaluation occurs inside `transaction.atomic()` |
| Test fails due to a duplicate pool name | Unique name already exists in chosen database | Use isolated test fixtures; avoid rerunning manual creates without checking |

**Debugging practice:** Use VS Code breakpoints or careful temporary logging to inspect values **before** the transaction, after each write, and after rollback. Do not log passwords, `.env` contents or other secrets.

---

## 11. Student Worksheet — Required Evidence

Complete this worksheet during the workshop. You may copy the table into a Markdown file named `WS08_Worksheet.md` in your project repository, or use the instructor-provided worksheet format.

| Section | Student response / evidence |
|---|---|
| Student / date / repository | Name, date, GitHub repository and branch |
| Prior knowledge | Responses to the three questions in Section 2 |
| Checkpoint 0 | Docker service status, Django check and current branch |
| Checkpoint A | Starting source, destination and total counts |
| Checkpoint B | Predicted and actual partial-update results; explanation |
| Checkpoint C | Successful atomic transfer values and transaction boundary |
| Checkpoint D | Automated test results and rollback explanation |
| Checkpoint E | Validation vs constraints; concurrency reasoning |
| Checkpoint F | Project-specific operation, business rule, code paths and tests |
| Debugging | One issue encountered, evidence, diagnosis and resolution |
| Reflection | Answers to Section 12 questions |
| Git evidence | Commit hash(es), pushed branch, relevant file paths |

### Suggested evidence screenshots

- Docker Compose services running.
- Successful transfer showing counts before and after.
- Test runner output showing all required tests passing.
- Relevant project-specific transaction implementation and test results.

Screenshots support—but do not replace—working code and written explanations.

---

## 12. Reflection

Answer each question in **two to four sentences**, using your own work as evidence.

1. What happened when the simulated failure occurred **without** a transaction? Why?
2. What changed when the related writes were inside `transaction.atomic()`?
3. Which business rule in your semester application benefits most from transactional protection?
4. How do database constraints and application validation work together?
5. What could happen if two users modify the same records at the same time?
6. What evidence demonstrates that your Milestone 2 transaction is correct and recoverable?

---

## 13. Deliverables & Submission

### Required deliverables

- Completed `WS08_Worksheet.md` or equivalent instructor worksheet.
- Updated Django models and migration files for the practice activity, where applicable.
- `core/services.py` with the atomic transfer example, or appropriately adapted code.
- Automated WS08 transaction tests and passing test output.
- Project-specific transaction implementation and verification evidence.
- Git commits and a pushed repository branch.

### Submission protocol

**During class:** Complete the worksheet, participate in the workshop review, and commit/push code and evidence to GitHub.

**If absent:** Complete the workshop independently and submit the completed worksheet to Brightspace as required by course policy. Commit/push code and evidence as usual.

**For everyone:** Follow the Brightspace instructions and due dates in the current Student Workplan. Do not overwrite previously submitted milestone tags or exported images.

### Recommended Git commands

```bash
git status
git add core/models.py core/services.py core/tests/ WS08_Worksheet.md
git commit -m "WS08 implement atomic transactions and rollback tests"
git push
```

Adapt file paths to your repository. Review `git status` before staging; never commit `.env`, credentials, database volumes or other secrets.

---

## 14. Milestone 2 Readiness Checklist

Before declaring the transaction portion of Milestone 2 ready, verify:

- [ ] The semester application's CRUD functionality from WS06 remains operational.
- [ ] Relevant WS07 searching, filtering or aggregation remains operational.
- [ ] At least one real project workflow uses an explicit transaction.
- [ ] A mid-operation failure rolls back **all** related changes.
- [ ] Input validation and relevant database constraints are in place.
- [ ] Tests demonstrate both successful and failed operations.
- [ ] The database remains consistent after the tests.
- [ ] The project README explains the transaction's purpose and how to verify it.
- [ ] GitHub contains the updated code and evidence.
- [ ] Milestone 1 submitted evidence remains unchanged.

> **Next:** Workshop 09 — Application Services, Validation & Business Rules builds on this transaction foundation. **Quiz 08 — Transactions & Data Integrity** checks your understanding of the principles and implementation decisions practiced here.

---

## 15. Further Reading

Use the documentation that matches your installed Django and PostgreSQL versions:

- Django — Database transactions: https://docs.djangoproject.com/en/stable/topics/db/transactions/
- Django — QuerySet API (`select_for_update`, `F` expressions): https://docs.djangoproject.com/en/stable/ref/models/querysets/
- Django — Constraints: https://docs.djangoproject.com/en/stable/ref/models/constraints/
- Django — Testing tools: https://docs.djangoproject.com/en/stable/topics/testing/tools/
- PostgreSQL — Transaction isolation: https://www.postgresql.org/docs/current/transaction-iso.html

**End of Workshop 08.**

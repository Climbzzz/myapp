# WS08 Worksheet — Transactions and Data Integrity

## Repository evidence

- Student: ____________________
- Date: ____________________
- Repository: Climbzzz/myapp
- Branch: ____________________

## Prior knowledge

1. If an order is inserted but inventory is not reduced, the database can contain an incomplete operation and inventory can be overstated.
2. Form/model validation gives user-facing application checks; database constraints enforce integrity even for writes that bypass forms.
3. Compare row counts and balances before and after a forced failure; the evidence should show every related write remained unchanged and no history/audit row was inserted.

## Checkpoint 0

- Docker Compose services: run `docker compose ps`
- Django system check: run `docker compose exec web python manage.py check`
- Current branch: run `git --no-pager status --short --branch`
- Record migration state: run `docker compose exec web python manage.py showmigrations core`

## Checkpoint A

Run `docker compose exec web python manage.py seed_ws08`, then use the Django shell to verify 10 source units and 2 destination units.

Expected:

- Source: 10
- Destination: 2
- Total: 12

A controlled starting state makes successful updates and rollbacks measurable.

## Checkpoint B

Without `transaction.atomic()`, a source write can commit first, then the simulated runtime exception can stop the destination write. The source becomes 7, the destination remains 2, and the total becomes 9. Catching the Python exception does not reverse an already committed ORM write because Django normally uses autocommit for individual writes.

Restore:

```python
from core.models import AllocationPool

AllocationPool.objects.filter(name="WS08 Source").update(available=10)
AllocationPool.objects.filter(name="WS08 Destination").update(available=2)
```

## Checkpoint C

`core/services.py` defines `transfer_allocation()` with `transaction.atomic()`. The block locks both pools, checks availability, updates both balances with `F()` expressions, and creates transfer history. It commits when the outermost block exits successfully.

Expected successful transfer of 3:

- Source: 7
- Destination: 5
- Total: 12

## Checkpoint D

Run:

```bash
docker compose exec web python manage.py test core.tests.AllocationTransferTests -v 2
```

The rollback test raises an exception after both balance updates and verifies both balances and history are unchanged. It proves an exception can roll back already issued writes, not only reject invalid input.

## Checkpoint E

- Validation: the transfer service rejects zero, negative, non-integer, same-pool, missing-pool, and insufficient-allocation requests before they leave partial data.
- Database constraints: the migration prevents quantity zero and same-pool transfer records.
- Concurrency: `select_for_update()` locks both pool rows in primary-key order before availability is checked. Separate PostgreSQL connections are needed for a real concurrency test.

Choose two protections and explain their gap:

1. ____________________
2. ____________________

## Checkpoint F — Semester-project operation

- Project-specific service: `core/services.py::move_announcement()`
- Business rule: an announcement's category change and its audit row must succeed or fail together.
- Writes: update `Announcement.category`, then insert `AnnouncementMove`.
- UI: `/announcements/<pk>/move/`
- Concurrency: the announcement and destination category are locked within `transaction.atomic()` before the category and audit writes.
- Tests: `core/tests.py::AnnouncementMoveTransactionTests`

## Debugging

Record one issue encountered, evidence, diagnosis, and resolution:

- Issue:
- Evidence:
- Diagnosis:
- Resolution:

## Reflection

1. What happened in the no-transaction simulation?
2. What changed inside `transaction.atomic()`?
3. Why is the announcement move business rule transactionally important?
4. How do validation and constraints complement one another?
5. What could happen with simultaneous category updates without locking?
6. What evidence proves rollback is correct?

## Git evidence

- Commit:
- Pushed branch:
- Relevant files:

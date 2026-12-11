# DBAS 3200 Django MyApp

## Run the application

```bash
docker compose up -d
docker compose exec web python manage.py migrate
docker compose exec web python manage.py check
```

Open `http://localhost:8000/` for the existing home page or
`http://localhost:8000/announcements/` for the announcement CRUD interface.

## Workshop 06 CRUD

The `core` app provides validated create and update forms for announcements.
Announcement records can be read, created, edited, and deleted through
the Django generic views. Deletion uses a confirmation page and only occurs
on POST.

The announcement list uses `select_related("category")` to avoid an additional
category query for every announcement. Categories use `PROTECT`, preventing
deletion of a category that is referenced by announcements.

## Test

```bash
docker compose exec web python manage.py test core
```

The test database is isolated from the normal application database.

## Workshop 07 advanced queries

The announcement list supports case-insensitive title/message search,
category filtering, and pagination. Invalid category values return no
announcements.

Create the repeatable workshop dataset:

```bash
docker compose exec web python manage.py seed_ws07
```

The command is repeatable and reports only newly created announcements.

## Workshop 08 transactions and data integrity

The allocation practice workflow uses `AllocationPool` and
`AllocationTransfer` models. Create the known dataset and run the transfer
service:

```bash
docker compose exec web python manage.py migrate
docker compose exec web python manage.py seed_ws08
docker compose exec web python manage.py shell
```

Inside the Django shell:

```python
from core.models import AllocationPool
from core.services import transfer_allocation

source = AllocationPool.objects.get(name="WS08 Source")
destination = AllocationPool.objects.get(name="WS08 Destination")
transfer_allocation(source.pk, destination.pk, 3)

source.refresh_from_db()
destination.refresh_from_db()
print(source.available, destination.available)
```

The semester-project transaction is the announcement category move:

- Open an announcement detail page.
- Choose **Move category**.
- The category update and `AnnouncementMove` audit row are committed together.
- Invalid moves do not change the announcement.

The relevant implementation is in `core/services.py`, with transaction tests
in `core/tests.py`. Complete evidence should be recorded in
`WS08_Worksheet.md`.

Run the workshop tests:

```bash
docker compose exec web python manage.py test core.tests.AllocationTransferTests core.tests.AnnouncementMoveTransactionTests -v 2
```

## Workshop 09 application services and validation

Announcements can also be created through the service-backed entry point:

- Open `/announcements/new-service/`.
- The form validates category, title, and message input.
- `create_announcement()` in `core/services.py` trims values, retrieves the
  category, rejects case-insensitive duplicate titles within that category,
  runs `full_clean()`, and saves inside `transaction.atomic()`.
- Invalid requests return the form with a visible non-field error and do not
  create a row.

The application-level duplicate check prevents ordinary duplicate submissions
but is not concurrency-safe by itself. A PostgreSQL functional unique constraint
would be needed for concurrent protection, with an existing-data audit before
any migration.

Run the WS09 tests:

```bash
docker compose exec web python manage.py test core.tests.CreateAnnouncementServiceTests -v 2
```

## Workshop 10 testing and reliability

The test suite is organized in `core/tests/` by models, services,
transactions, and views.

```bash
docker compose exec web python manage.py test core.tests -v 2
docker compose exec web python manage.py test core.tests.test_transactions -v 2
```

The service-backed announcement create view requires authentication.
Anonymous service POST requests are redirected without creating a record.

The controlled outage/recovery procedure and reproducible quality checks are
documented in `docs/qa-runbook.md`. Test results and residual risks are
recorded in `docs/WS10_Worksheet.md` and `docs/qa-summary.md`.

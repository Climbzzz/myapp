# DBAS 3200 - Django MyApp

MyApp is a database-backed Django application for managing announcements,
categories, allocation transfers, and announcement category moves. It is
designed as a controlled Docker Compose demonstration for DBAS 3200.

## Technology stack

- Python 3.12
- Django 5.2
- PostgreSQL 16
- Docker and Docker Compose

## Prerequisites

- Docker Engine with Docker Compose
- Git
- A private local `.env` file

## Configuration

Copy the placeholder environment file:

```bash
cp .env.example .env
```

Replace placeholder values in `.env` locally. The real `.env` is ignored by
Git. Required variable names are documented in `.env.example` and no secret
values should be committed.

## Start

```bash
docker compose up -d --build
docker compose ps
docker compose exec web python manage.py migrate
docker compose exec web python manage.py check
```

Open `http://localhost:8000/`.

Database services use the persistent `pgdata` Docker volume. Do not run
`docker compose down -v`.

## Test

Run the complete WS10 test suite:

```bash
docker compose exec web python manage.py test core.tests -v 2
```

Run one test module:

```bash
docker compose exec web python manage.py test core.tests.test_transactions -v 2
```

## Demo data

Create repeatable synthetic announcement data:

```bash
docker compose exec web python manage.py seed_ws11
```

The command reports only newly created records and does not delete existing
data.

## Key workflows

- Announcements: list, detail, create, update, and delete
- Advanced ORM: case-insensitive search, category filtering, pagination,
  aggregation, and `select_related()`
- Transfer service: validates pools and quantity, updates balances, and records
  transfer history atomically
- Announcement move service: validates the move, updates the category, and
  creates audit history in one transaction
- Service-backed announcement creation: normalizes input, validates duplicate
  titles case-insensitively within a category, and requires authentication

## Documentation

- [Architecture](docs/architecture.md)
- [Deployment checklist](docs/deployment-checklist.md)
- [Operations runbook](docs/operations-runbook.md)
- [WS10 QA runbook](docs/qa-runbook.md)
- [WS10 QA summary](docs/qa-summary.md)
- [Release manifest](docs/release-manifest.md)
- [Portfolio summary](docs/portfolio-summary.md)
- [WS11 worksheet](docs/WS11_Worksheet.md)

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

# QA Runbook

## 1. Prerequisites

- VS Code, Docker, Docker Compose, Git, and the repository.
- Preserve the `.env` file locally; never commit it or its credentials.
- Compose services: `db` (PostgreSQL 16) and `web` (Django).

## 2. Start and verify

```bash
docker compose up -d
docker compose ps
docker compose exec web python manage.py check
docker compose exec web python manage.py migrate --check
docker compose exec web python -m django --version
docker compose exec web python manage.py shell -c \
  "from django.db import connection; connection.ensure_connection(); print('Database connection OK')"
```

The web container's database host must be `db`, not `localhost`.

## 3. Run tests

Run the complete suite:

```bash
docker compose exec web python manage.py test core.tests -v 2
```

Run one focused module:

```bash
docker compose exec web python manage.py test core.tests.test_transactions -v 2
```

Run one test:

```bash
docker compose exec web python manage.py test \
  core.tests.test_services.CreateAnnouncementServiceTests.test_duplicate_title_is_rejected_without_extra_row -v 2
```

Django creates a separate test database for database-backed tests. Do not use
`--keepdb` to replace this database isolation. PostgreSQL credentials must have
test-database creation privileges.

## 4. Debugging

```bash
docker compose logs --tail=100 web
docker compose logs --tail=100 db
```

Read the first relevant traceback location. Distinguish:

- assertion failure: behavior differs from the test expectation;
- ValidationError: input or model validation rejected the operation;
- IntegrityError: a database constraint rejected persistence;
- OperationalError: PostgreSQL or the connection was unavailable.

Logging contains operation names and IDs, never passwords, connection strings,
personal data, or secrets.

## 5. Controlled outage and recovery

Perform this only on the local development environment.

```bash
docker compose ps
docker compose exec web python manage.py check --database default
docker compose exec web python manage.py shell -c \
  "from core.models import Category; c=Category.objects.create(name='WS10 Recovery Baseline'); print(c.pk, c.name)"
```

Record the baseline primary key and name.

```bash
docker compose stop db
docker compose exec web python manage.py shell -c \
  "from core.models import Category; print(Category.objects.count())"
```

An `OperationalError` is expected while PostgreSQL is stopped.

```bash
docker compose start db
docker compose ps
docker compose exec web python manage.py shell -c \
  "from django.db import connection; connection.ensure_connection(); print('Database connection OK')"
docker compose exec web python manage.py shell -c \
  "from core.models import Category; print(Category.objects.filter(name='WS10 Recovery Baseline').exists())"
```

If stale web connections remain after PostgreSQL is healthy:

```bash
docker compose restart web
```

Do not run `down -v`, `volume rm`, or destructive database commands. Stopping
and restarting PostgreSQL verifies service recovery and persistence on the
named `pgdata` volume; it does not test backup restore.

## 6. Known limitations

- No non-admin application authentication UI is currently implemented.
- The service duplicate check is application-level and may race under concurrent
  requests. A functional PostgreSQL unique constraint is required for a
  concurrency-safe safeguard.
- The outage drill is not a backup-and-restore test.

## 7. Escalation

If test database creation is denied, confirm the configured PostgreSQL role
and ask an authorized instructor or administrator for test-database privileges.
Do not change volumes or credentials to conceal the failure.

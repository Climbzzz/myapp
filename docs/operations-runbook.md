# Operations Runbook - MyApp

## Preconditions

- Docker Engine and Docker Compose are available.
- The repository is checked out at the documented WS11 candidate commit.
- A private `.env` file exists, created from `.env.example`.
- Ports `8000` and PostgreSQL port `5432` are available locally.

## Start

```bash
docker compose up -d --build
docker compose ps
docker compose exec web python manage.py migrate
docker compose exec web python manage.py check
```

Open `http://localhost:8000/`.

## Verify

```bash
docker compose exec web python manage.py migrate --check
docker compose exec web python manage.py shell -c \
  "from django.db import connection; connection.ensure_connection(); print('Database connection OK')"
docker compose exec web python manage.py test core.tests -v 2
```

## Diagnose

```bash
docker compose ps
docker compose logs --tail=100 web
docker compose logs --tail=100 db
```

Do not print `.env` contents or database credentials.

## Recover from web failure

```bash
docker compose up -d --build --no-deps web
docker compose ps
docker compose exec web python manage.py check
```

Verify the synthetic sample:

```bash
docker compose exec web python manage.py shell -c \
  "from core.models import Announcement; print(Announcement.objects.filter(title='WS11 Synthetic Persistence Sample').exists())"
```

## Recover database service

Wait for PostgreSQL health to become `healthy`:

```bash
docker compose start db
docker compose ps
docker compose exec web python manage.py shell -c \
  "from django.db import connection; connection.ensure_connection(); print('Database connection OK')"
docker compose restart web
```

## Stop without deleting data

```bash
docker compose down
```

Never use `docker compose down -v` or delete the `pgdata` volume during
recovery or controlled demonstration.

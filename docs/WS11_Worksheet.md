# WS11 Worksheet - Deployment, Documentation and Professional Portfolio

| Item | Student response/evidence |
|---|---|
| Repository and branch | `Climbzzz/myapp`, `main` |
| Starting commit SHA | `ef79037` baseline, with subsequent implementation commits in progress |
| Compose services | `db`, `web` |
| Named volume | `pgdata` |
| WS10 test suite before WS11 | Run in Docker: `docker compose exec web python manage.py test core.tests -v 2` |
| Current commit SHA | Add after final commit |
| GitHub URL | Repository URL to be added |

## Section 1 - Starting state

The project is a Django/PostgreSQL application with announcement CRUD,
advanced ORM queries, allocation transfers, category moves, application
services, and WS10 automated tests.

## Section 2 - Configuration and deployment

Required environment variable names only:

- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG`
- `DJANGO_ALLOWED_HOSTS`
- `POSTGRES_DB`
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `POSTGRES_HOST`
- `POSTGRES_PORT`

Run:

```bash
git check-ignore -v .env
git ls-files .env
docker compose up -d --build
docker compose ps
docker compose exec web python manage.py check
docker compose exec web python manage.py check --deploy
docker compose exec web python manage.py migrate --check
docker compose exec web python manage.py test core.tests -v 2
```

`check --deploy` warnings must be recorded in the deployment checklist and
evaluated against controlled local versus public production use.

## Section 3 - Persistence and operations

Create and verify the synthetic sample:

```bash
docker compose exec web python manage.py seed_ws11
docker compose exec web python manage.py shell -c \
  "from core.models import Announcement; print(list(Announcement.objects.filter(title='WS11 Synthetic Persistence Sample').values_list('pk','title'))) "
docker compose up -d --build --no-deps web
docker compose exec web python manage.py shell -c \
  "from core.models import Announcement; print(Announcement.objects.filter(title='WS11 Synthetic Persistence Sample').values_list('pk','title'))"
```

Record the primary key and before/after query result. Never record secret
values or sensitive personal data.

## Section 4 - Architecture and documentation

The browser sends a POST to a Django URL. Middleware and authentication apply,
the form validates input, the service normalizes and validates the workflow,
Django ORM performs persistence, and PostgreSQL returns committed state.
Validation is enforced by forms and models, business rules are enforced in
services, authorization is server-side, and database constraints protect stored
integrity.

Documentation:

- [Architecture](architecture.md)
- [Deployment checklist](deployment-checklist.md)
- [Operations runbook](operations-runbook.md)
- [WS10 QA runbook](qa-runbook.md)
- [Release manifest](release-manifest.md)
- [Portfolio summary](portfolio-summary.md)

## Section 5 - Portfolio and reflection

Strongest technical accomplishment:

- Atomic transfer and category-move workflows with rollback tests and explicit
  database-state assertions.

Public-production limitation:

- A concurrency-safe database uniqueness constraint, public HTTPS hosting,
  secret management, authorization across every mutation, monitoring, and tested
  backup/restore remain before public production readiness.

Next improvement:

- Add the functional unique constraint for the duplicate-title rule after
  checking existing data, and handle `IntegrityError` outside the atomic block.

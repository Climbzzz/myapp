# Release Manifest - WS11 Candidate

- Project: `Climbzzz/myapp`
- Date: 2026-12-11
- Git commit SHA: Pending final WS11 commit
- New release tag: Pending final review
- Docker image name and image ID: Obtain with `docker compose images`
- Django/Python/PostgreSQL versions: Django 5.2, Python 3.12, PostgreSQL 16
- Required environment variable names:
  `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`,
  `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`,
  `POSTGRES_PORT`
- Database migration status: Verify with `docker compose exec web python manage.py migrate --check`
- Automated test command:
  `docker compose exec web python manage.py test core.tests -v 2`
- Automated test result: Pending Docker-backed execution
- Sample data approach: Repeatable `seed_ws11` synthetic record
- Known issues:
  - Case-insensitive duplicate protection is service-level rather than a
    database functional constraint.
  - This is a controlled demonstration, not public production deployment.
- Documentation index:
  [architecture](architecture.md),
  [deployment checklist](deployment-checklist.md),
  [operations runbook](operations-runbook.md),
  [QA runbook](qa-runbook.md),
  [portfolio summary](portfolio-summary.md)

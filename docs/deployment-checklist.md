# Deployment Checklist - WS11 Candidate

| Check | Expected result | Actual result | Evidence |
|---|---|---|---|
| Repository clean or intentional changes documented | Yes | To be recorded at release | `git status --short` |
| Secrets excluded from Git | Yes | `.env` is ignored and `.env.example` is tracked | `git check-ignore -v .env` |
| Containers start | Services running and healthy | Verify in controlled Docker environment | `docker compose up -d --build` |
| Django system checks | No blocking errors | Run before release | `docker compose exec web python manage.py check` |
| Deploy diagnostics | Warnings recorded and explained | Run before release | `docker compose exec web python manage.py check --deploy` |
| Database migrations | Current | Verify migration state | `docker compose exec web python manage.py migrate --check` |
| Automated tests | Passing or failures explained | WS10 suite package is available | `docker compose exec web python manage.py test core.tests -v 2` |
| Core CRUD workflow | Works | CRUD tests in the test package | `core.tests.test_views.AnnouncementViewTests` |
| Business rule rejection | No invalid write | Service tests assert unchanged counts | `core.tests.test_services.CreateAnnouncementServiceTests` |
| Transaction rollback | State unchanged after failure | Transaction tests assert both workflows | `core.tests.test_transactions` |
| Persistence after app rebuild | Data retained | Rebuild only `web` | `docker compose up -d --build --no-deps web` |
| Known limitations documented | Yes | QA and portfolio documents identify residual risk | [qa-summary.md](qa-summary.md) |

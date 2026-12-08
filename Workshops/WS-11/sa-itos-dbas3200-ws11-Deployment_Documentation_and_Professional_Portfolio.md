# DBAS 3200 — Workshop 11: Deployment, Documentation & Professional Portfolio

**Fall 2026 | Student self-guided workshop**  
**Instructor:** Davis Boudreau  
**Course:** DBAS 3200 — Data-Driven Application Programming  
**Workshop:** WS11  
**Estimated time:** 6–8 hours of guided work, plus final project completion  
**Environment:** VS Code, Django, PostgreSQL, Docker Compose, Git/GitHub, Markdown and an office software suite  
**Learning outcomes:** LO1–LO8, with particular emphasis on LO2, LO5, LO6, LO7 and LO8  
**Assessment connection:** Quiz 11; Milestone 3 — Quality Assurance & Deployment Readiness; Final Project and Professional Portfolio  
**Starting point:** Your WS06–WS10 semester application, Milestone 1 and 2 submissions, and WS10 QA evidence

> **Evidence and safety policy:** Work in a development or controlled demonstration environment. Do not expose database credentials, secret keys, real client information, or unrestricted administrative interfaces. Keep Milestone 1 and 2 Git tags, exported Docker images, and submitted evidence unchanged. Deployment readiness does **not** require placing your application on the public internet.

## 1. Overview

### Purpose

You have developed a database-backed Django application with CRUD operations, advanced ORM queries, transactional services, business rules, and automated tests. The final step is to make that work reproducible, explainable, supportable, and suitable for a professional portfolio. In this workshop you will prepare a controlled deployment configuration, package the application, write operating documentation, and assemble evidence for a final demonstration.

### Why this matters

A working application is not a deliverable if another developer cannot configure it, verify its data, understand its limits, or recover it after an outage. Professional software delivery includes environment configuration, repeatable startup and testing, secure secret handling, operational documentation, and evidence that the system meets its requirements.

### Learning objectives

By the end of WS11, you will be able to:

1. Distinguish local development, controlled demonstration, and public production deployment.
2. Identify deployment settings that must change when moving beyond Django's development server.
3. Validate configuration without committing credentials or other secrets.
4. Build and verify a repeatable Docker Compose deployment demonstration.
5. Demonstrate persistent PostgreSQL data across an application container rebuild.
6. Write an installation guide, configuration reference, operations runbook, and test summary.
7. Prepare a portfolio-ready project description and evidence-based presentation.
8. Perform a final readiness review and identify unresolved risks honestly.

## 2. Learning outcomes and assessment alignment

| Official learning outcome | WS11 evidence |
|---|---|
| LO1 — Implement a Data Access Layer | Document models, relationships, ORM and services |
| LO2 — Create and manage a data connection | Environment configuration, health checks, recovery notes |
| LO3 — Use a language-specific programming interface | Demonstrate Django ORM and application workflows |
| LO4 — Manipulate data within the application | Working CRUD and search/filter demonstration |
| LO5 — Exercise application-level transactional control | Demonstrate success and rollback with tests |
| LO6 — Develop professionalism in a project-managed context | Release checklist, change log, reproducible packaging |
| LO7 — Enhance a professional portfolio | Project overview, screenshots, GitHub evidence and reflection |
| LO8 — Produce professional communication documents and presentations | README, technical documentation, operations runbook and presentation |

## 3. Prior knowledge and starting-state check

Before beginning, confirm that you have a working Django/PostgreSQL project and the completed WS10 QA runbook. Use your actual service names in place of `web` and `db` where they differ.

```bash
git status
git log -5 --oneline
docker compose config --services
docker compose ps
docker compose exec web python manage.py check
docker compose exec web python manage.py test
```

**Checkpoint 3.1:** Record the Git commit, service names, test count, and any failures in your worksheet. If the suite is not passing, document the reason before continuing. Do not conceal failures by deleting tests.

## 4. Concepts and theory

### 4.1 Deployment is more than running a container

A delivery package includes application source or image, configuration instructions, database schema and migrations, persistent data storage, validation tests, startup and recovery commands, and user-facing documentation. Your instructor should be able to reproduce a demonstration from a clean checkout using documented prerequisites.

### 4.2 Three environments

| Environment | Typical characteristics | What WS11 requires |
|---|---|---|
| Development | Debugging tools, local secrets, rapid iteration | Existing working application |
| Controlled demonstration | Repeatable startup, sample data, limited access, documented settings | **Required** |
| Public production | Hardened HTTP server, TLS, secret management, monitoring, backups, patching | **Not required**; explain the additional work |

**Important:** Django's `runserver` is a development server. A passing `manage.py check --deploy` is a configuration review, **not** proof that an application is production-ready. A production deployment also needs a supported application server, HTTPS termination, secure secret storage, network controls, monitoring, and an operational backup/restore process.

### 4.3 Configuration versus secrets

Configuration describes how the app runs. Secrets grant access. The repository may contain `.env.example` with placeholder values; it must not contain the real `.env`, database password, or Django `SECRET_KEY`.

### 4.4 Reproducibility and traceability

Use a stable Git commit or new WS11 release tag and record the Docker image identifier, configuration prerequisites, test results, and instructions for reproducing the same outcome. Preserve previously submitted milestone artifacts rather than reassigning old tags.

## 5. Guided Activity A — Audit configuration and secrets

### A1. Review the repository

```bash
git status --short
git ls-files
git check-ignore .env
```

If `.env` is tracked, stop and notify your instructor. Removing a secret from the latest commit does not remove it from Git history; exposed credentials must be rotated and history remediation planned. Do not print real secret values into your worksheet.

### A2. Create or review `.env.example`

The example file is documentation, not an active secret file. Adapt the variable names to your actual settings:

```dotenv
# .env.example — placeholders only
DJANGO_SECRET_KEY=replace-with-a-new-private-value
DJANGO_DEBUG=1
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
POSTGRES_DB=myapp
POSTGRES_USER=myapp
POSTGRES_PASSWORD=replace-with-a-private-value
POSTGRES_HOST=db
POSTGRES_PORT=5432
```

Make sure `.gitignore` excludes the real `.env`:

```gitignore
.env
.env.*
!.env.example
__pycache__/
*.py[cod]
.pytest_cache/
```

**Checkpoint A:** Explain why the example is safe to commit but an actual `.env` is not. Show that `.env` is ignored without displaying its contents.

### A3. Validate Django settings safely

Your project may already use environment variables. If not, the following is an **illustration**, not a replacement for the entire `settings.py`:

```python
# settings.py — relevant excerpt
import os

SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
DEBUG = os.environ.get("DJANGO_DEBUG", "0") == "1"
ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost").split(",")
    if host.strip()
]
```

The Docker Compose `env_file` setting or equivalent must provide these variables inside the application container. Your existing database configuration should use the corresponding `POSTGRES_*` values. Do not create a second, conflicting configuration system just for this exercise.

Run:

```bash
docker compose exec web python manage.py check
```

Then, **as a diagnostic exercise**, run:

```bash
docker compose exec web python manage.py check --deploy
```

Record each warning, its relevance, and whether it applies to the controlled local demonstration or a future public deployment. Do not turn off warnings by weakening security settings.

## 6. Guided Activity B — Build a controlled deployment checklist

Create `docs/deployment-checklist.md` with the following table and fill in real results:

| Check | Expected result | Actual result | Evidence |
|---|---|---|---|
| Repository clean or intentional changes documented | Yes | | |
| Secrets excluded from Git | Yes | | |
| Containers start | Services running | | |
| Django system checks | No blocking errors | | |
| Database migrations | Current | | |
| Automated tests | Passing or explained | | |
| Core CRUD workflow | Works | | |
| Business rule rejection | No invalid write | | |
| Transaction rollback | Unchanged state after failure | | |
| Persistence after app rebuild | Data retained | | |
| Known limitations documented | Yes | | |

**Checkpoint B:** A checklist item must have an observed result, not just a checkmark. Record a command, test name, screenshot, or other verifiable evidence.

## 7. Guided Activity C — Reproduce the application with Docker Compose

### C1. Identify your services and volumes

```bash
docker compose config --services
docker compose config --volumes
docker compose ps
```

Read the effective configuration without copying secret values into the worksheet. Confirm that PostgreSQL stores its data in a named volume or another deliberately persistent location.

### C2. Start and inspect

```bash
docker compose up -d --build
docker compose ps
docker compose exec web python manage.py check
docker compose exec web python manage.py showmigrations
```

Apply migrations only if necessary:

```bash
docker compose exec web python manage.py migrate
```

If your project has an explicit, safe demo-data command, run it and document whether it is repeatable. Do **not** assume that a `seed` command exists. You may use Django's admin or your own UI to create one identifiable, non-sensitive sample record.

### C3. Verify persistence across an application rebuild

1. Create a sample record through your application's normal workflow and record its ID or another safe identifier.
2. Verify that the record appears in the application and database.
3. Rebuild and restart **only the application service**:

```bash
docker compose up -d --build --no-deps web
```

4. Verify that the same record is still present.
5. Record the before-and-after result in your worksheet.

> **Never run `docker compose down -v` during this exercise.** The `-v` flag removes named volumes and can delete your PostgreSQL data. Rebuilding an application container is not the same as testing a full database backup and restore.

**Checkpoint C:** Provide a before/after screenshot or safe query result showing the same record persists across the application container rebuild.

## 8. Guided Activity D — Create an operator runbook

Create `docs/operations-runbook.md`. The following is a starting template; adapt every command to your project.

```markdown
# Operations Runbook — <Project Name>

## Preconditions
- Docker Engine and Compose available
- Repository checked out at documented commit/tag
- Private .env created from .env.example
- Required ports available

## Start
1. docker compose up -d --build
2. docker compose ps
3. docker compose exec web python manage.py check
4. docker compose exec web python manage.py migrate

## Verify
- Open <local demonstration URL>
- Confirm a database-backed page works
- Run docker compose exec web python manage.py test

## Diagnose
- docker compose ps
- docker compose logs --tail=100 web
- docker compose logs --tail=100 db

## Recover from application service failure
- docker compose up -d --build --no-deps web
- Repeat health and data verification

## Known issues and escalation
- <document known limits and who to contact>

## Stop without deleting data
- docker compose down
```

Use `docker compose down` only after understanding how your database volume is configured. For an actual production service, backup/restore and service management need a separate approved plan.

**Checkpoint D:** Ask another student to follow your runbook, or follow it yourself from a clean terminal. Record one instruction you had to clarify.

## 9. Guided Activity E — Document the application architecture

Create `docs/architecture.md` containing:

1. A short problem statement and intended user roles.
2. A component diagram (Mermaid is recommended) showing browser, Django, service layer, ORM, and PostgreSQL.
3. An ERD or model relationship diagram with at least the entities in your semester application.
4. The request path for one meaningful CRUD operation.
5. The transaction boundary for one multi-write business operation.
6. Where validation, authorization, and database constraints are enforced.
7. The persistence mechanism and major dependencies.

**Example Mermaid diagram — adapt the labels:**

```mermaid
flowchart LR
    A[User browser] --> B[Django view and form]
    B --> C[Application service]
    C --> D[Django ORM]
    D --> E[(PostgreSQL)]
    C --> F[Validation and business rules]
```

**Checkpoint E:** Explain which layer enforces a project-specific rule and which database constraint protects it under concurrent requests. If your application has no such constraint, state the limitation rather than inventing one.

## 10. Guided Activity F — Create a technical README

Your repository's top-level `README.md` must enable an instructor or another developer to understand and run the project. Include:

- Project title, purpose, intended users, and key capabilities.
- Technology stack and prerequisites.
- Setup steps using `.env.example` and Docker Compose.
- Migration, test, and demonstration commands.
- Local URL and safe sample-data instructions.
- Data model and application service overview.
- Links to architecture, deployment checklist, QA runbook, and operations runbook.
- Evidence of Milestone 1, Milestone 2, and WS10 without changing historical tags.
- Known limitations, security considerations, and future improvements.
- Contributor and course attribution where appropriate.

### Documentation quality check

Ask a peer to identify one missing prerequisite and one ambiguous instruction. Revise the README and record the improvement in your worksheet.

## 11. Guided Activity G — Build professional portfolio evidence

Create `docs/portfolio-summary.md` (approximately 300–500 words) with these headings:

1. **Problem and users** — What operational or business problem does your application address?
2. **Your contribution** — Which features and decisions did you implement?
3. **Architecture and data** — How do Django and PostgreSQL work together?
4. **Reliability** — What do tests, constraints, and transactions protect?
5. **Evidence** — Link to Git commits, safe screenshots, test results, and documentation.
6. **Reflection and next steps** — What would you improve before public production deployment?

Do not include passwords, personal records, or confidential customer information in screenshots. Use synthetic data for portfolio demonstrations.

### Presentation plan

Prepare a **5–7 minute demonstration** supported by a concise slide deck or office-suite document:

| Segment | Suggested time | Evidence |
|---|---:|---|
| Problem, users and scope | 1 min | Requirements and architecture |
| Working application | 2 min | CRUD and useful query |
| Business rule and transaction | 1–2 min | Successful operation and rejected/rollback path |
| Quality and reliability | 1 min | Test suite, recovery notes |
| Reflection and future work | 1 min | Limitations and portfolio summary |

These times are a rehearsal guide, not a separate grading weight. Keep the demonstration focused on your own application rather than replaying the reference workshop.

## 12. Guided Activity H — Prepare a release candidate

### H1. Final checks

```bash
docker compose exec web python manage.py check
docker compose exec web python manage.py test
docker compose ps
git status
```

Review your test suite and document any failure. If an issue remains unresolved, describe its impact and a proposed next step.

### H2. Record a release manifest

Create `docs/release-manifest.md` with:

```markdown
# Release Manifest — WS11 Candidate

- Project:
- Date:
- Git commit SHA:
- New release tag (if used):
- Docker image name and image ID:
- Django/Python/PostgreSQL versions:
- Required environment variable names (not values):
- Database migration status:
- Automated test command and result:
- Sample data approach:
- Known issues:
- Documentation index:
```

To inspect the application image without publishing it:

```bash
docker compose images
```

If your course requires a portable Docker image archive, use the **actual built image name** from `docker compose images`:

```bash
# Example only — replace with your actual image name and tag.
docker image save -o ws11-app-image.tar your-app-image:tag
```

An exported **application image is not a database backup**. PostgreSQL data lives separately. Document this distinction in the release manifest. Avoid adding very large image archives to Git; follow the instructor's Brightspace upload instructions.

### H3. Preserve historical evidence

Do not move or overwrite Milestone 1 or Milestone 2 tags or exported images. Commit the WS11 documentation and code separately:

```bash
git status
git add README.md docs/
git commit -m "docs: prepare WS11 deployment and portfolio evidence"
git push
```

If your project includes other code changes, review and stage them deliberately. A new tag such as `ws11-release-candidate` may be created after the final commit, but do not reuse an earlier milestone tag.

**Checkpoint H:** Record the Git SHA, test results, image identifier, and known limitations.

## 13. Independent challenge — Your semester application

Using **your own** semester project, complete the following:

1. Show a fresh checkout can be configured from your README and `.env.example` without committing secrets.
2. Demonstrate the Docker Compose services starting and Django system checks completing.
3. Demonstrate at least one useful CRUD operation and one advanced ORM query.
4. Demonstrate a business rule that rejects invalid input without persisting it.
5. Demonstrate a multi-write transaction that commits on success and rolls back on failure.
6. Run your WS10 test suite and report actual pass/fail results.
7. Rebuild the application container and show that the sample PostgreSQL record persists.
8. Produce the required architecture, operations, QA, release, and portfolio documentation.
9. Rehearse the 5–7 minute final presentation and identify one improvement.

**Milestone 3 connection:** Your documented QA, reproducibility, diagnostics, and recovery evidence support Milestone 3. **Final Project connection:** Your integrated application, portfolio and presentation support the final assessment. The final grading weights and due dates are specified separately in the official assessment instructions.

## 14. Verification checklist

- [ ] My application runs in a controlled Docker Compose demonstration.
- [ ] `.env.example` contains placeholders; actual secrets are excluded from Git.
- [ ] I reviewed and documented Django deployment-check warnings.
- [ ] `manage.py check` succeeds or outstanding issues are explained.
- [ ] Database migrations are documented and current.
- [ ] The automated test suite has a recorded result.
- [ ] My application supports meaningful CRUD and advanced ORM operations.
- [ ] I can demonstrate a valid business operation and a rejected operation.
- [ ] I can show a transaction rollback with unchanged database state.
- [ ] PostgreSQL sample data survives an application container rebuild.
- [ ] README, architecture, deployment checklist, operations runbook, and release manifest are complete.
- [ ] QA runbook and WS10 debugging/recovery evidence are linked.
- [ ] My portfolio summary and presentation are ready.
- [ ] Historical milestone Git tags and image archives remain unchanged.

## 15. Troubleshooting reference

| Symptom | Likely cause | Safe investigation |
|---|---|---|
| `DisallowedHost` | Host not listed in `ALLOWED_HOSTS` | Check the requested hostname and local environment configuration |
| Missing `SECRET_KEY` | Environment variable not passed into container | Review Compose environment wiring without printing the secret |
| Database connection refused | DB service not ready or incorrect host/port | `docker compose ps`, DB logs, connection settings |
| Missing table | Migration not applied | `showmigrations`, then `migrate` if appropriate |
| Tests fail after documentation changes | Existing defect or environment mismatch | Run the focused failing test and inspect traceback |
| Sample record disappears | Wrong database, ephemeral storage or recreated volume | Inspect service config and volume mapping; do not delete volumes |
| Static files absent in production-like mode | Static asset pipeline not configured | Document requirement for `collectstatic` and a serving strategy |
| `check --deploy` warnings | Security settings incomplete for public deployment | Record and explain warnings; do not claim production readiness |
| Image archive too large | Full application image exported | Follow submission limits; do not commit image tar to Git |

## 16. Worksheet — WS11

Complete this worksheet during the workshop. Use concise answers, commands, screenshots, or Git references as evidence.

### Section 1 — Starting state

1. What is your project name, repository URL, and starting commit SHA?
2. Which Docker Compose services and named volumes does your project use?
3. What is the result of the WS10 test suite before WS11 changes?

### Section 2 — Configuration and deployment

4. Which environment variables are required? List **names only**, never secret values.
5. How did you verify that `.env` is not tracked by Git?
6. Which `check --deploy` warnings did you see, and what would be needed for public production use?
7. What are the exact steps for a controlled local demonstration?

### Section 3 — Persistence and operations

8. Which sample record did you use for the persistence test (synthetic identifier only)?
9. What happened to that record after rebuilding the application container?
10. Which runbook command helped you verify or diagnose the application?

### Section 4 — Architecture and documentation

11. Describe one complete request path from browser to PostgreSQL.
12. Where are your business rules, transaction boundaries, and database constraints enforced?
13. What feedback did you receive when another person followed your README or runbook?

### Section 5 — Portfolio and reflection

14. What is the strongest technical accomplishment in your project, and what evidence supports it?
15. What is one limitation that prevents you from claiming public production readiness?
16. Which test, documentation, or deployment step would you improve next?

### Section 6 — Evidence index

| Required evidence | File path, screenshot, command output or Git link |
|---|---|
| Updated README | |
| Architecture document / ERD | |
| Deployment checklist | |
| Operations runbook | |
| WS10 QA runbook and test result | |
| Persistence verification | |
| Release manifest | |
| Portfolio summary | |
| Presentation | |
| WS11 Git commit | |

## 17. Deliverables and submission to Brightspace

### In class

Complete the WS11 worksheet and review your checkpoints with the instructor. Be ready to demonstrate the application and explain one technical decision. The instructor may ask you to repeat a test or explain an unresolved warning.

### If absent

Submit the completed worksheet to Brightspace, including sufficient screenshots, command output, or repository references to demonstrate each checkpoint. An absence does not remove the requirement to complete and push your work.

### Required GitHub evidence

Commit and push your project code and documentation. Your repository should contain:

```text
README.md
.env.example
docs/
    architecture.md
    deployment-checklist.md
    operations-runbook.md
    release-manifest.md
    portfolio-summary.md
    qa-runbook.md              # from WS10, or linked equivalent
```

Use your project's actual file naming where it differs. Include a link to the automated tests and any safe evidence screenshots. Do not commit real `.env` files, secrets, database dumps containing sensitive data, or exported Docker image archives.

### Brightspace submission

Submit the WS11 worksheet (Markdown, PDF, or instructor-approved format) and the GitHub repository URL. Include the new WS11 commit SHA, a brief demonstration summary, and any evidence that cannot reasonably be stored in Git. The final project submission requirements will be issued separately.

## 18. Evaluation guide — A / P / T / F / R

| Level | Description | Typical evidence |
|---|---|---|
| **A — Advanced** | Independently reproducible, secure-by-design demonstration with complete evidence and clear limitations | Another student can follow the runbook; verified persistence, tests and presentation |
| **P — Proficient** | Core requirements completed correctly with minor documentation gaps | Working Compose demo, passing tests, clear README and release manifest |
| **T — Transitional** | Partial reproducibility or incomplete evidence; instructor support needed | Missing checks or unclear recovery instructions |
| **F — Foundational** | Major gaps in startup, testing, security or documentation | Incomplete or unreliable demonstration |
| **R — Requires improvement** | Work not yet sufficient to demonstrate the outcomes | Missing submission or critical unaddressed errors |

The workshop guide supports formative feedback. The official Milestone 3 and Final Project rubrics determine their respective graded assessments.

## 19. Exit evidence — Demonstrate, Explain, Improve

**Demonstrate:** Show your controlled Docker Compose application, a database-backed workflow, an automated test result, and persistent data after an application rebuild.

**Explain:** Describe your service and transaction boundaries, what your QA evidence establishes, and why your configuration is not automatically production-ready.

**Improve:** Make one documented change based on a test, runbook rehearsal, or peer review. Commit the improvement and reference its Git SHA in your worksheet.

## 20. Knowledge building — Quiz 11 preview

Quiz 11 will assess deployment environments, Django configuration, secret management, Docker Compose reproducibility, persistent storage, documentation, operational readiness, and professional portfolio evidence. It is separate from the graded project demonstration.

## 21. Further reading

- Django documentation — Deployment checklist: https://docs.djangoproject.com/en/stable/howto/deployment/checklist/
- Django documentation — Testing in Django: https://docs.djangoproject.com/en/stable/topics/testing/
- Docker documentation — Docker Compose: https://docs.docker.com/compose/
- Docker documentation — Volumes: https://docs.docker.com/engine/storage/volumes/
- Git documentation — Tags: https://git-scm.com/book/en/v2/Git-Basics-Tagging

---

**Workshop completion standard:** Your application should be reproducible in a controlled environment, supported by meaningful tests and operating documentation, and represented by a professional, evidence-based portfolio narrative. Do not claim public production readiness unless the additional requirements have actually been implemented and verified.

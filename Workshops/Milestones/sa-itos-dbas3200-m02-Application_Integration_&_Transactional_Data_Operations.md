# DBAS 3200 — Data-Driven Application Programming

# Milestone 02 — Application Integration & Transactional Data Operations

**Fall 2026 | Formal Semester Project Assessment | Student Assignment & 100-Point Rubric**

| Field | Details |
|---|---|
| Course | DBAS 3200 — Data-Driven Application Programming |
| Instructor | Davis Boudreau |
| Assessment | Milestone 02 — Application Integration & Transactional Data Operations |
| Prerequisite | Completed Milestone 01 and WS06–WS09 |
| Learning outcomes | Primarily LO1, LO3, LO4, LO5, LO6; supporting LO2, LO7, LO8 |
| Assessment category | Projects and Milestones — 40% of course total |
| Assignment score | 100 points |
| Proposed course weighting | **10% — pending instructor approval**; do not publish as finalized until confirmed |
| Due date | **To be confirmed in Brightspace** |
| Development environment | Django, PostgreSQL, Python, Docker Compose, Git/GitHub |
| Submission | Complete portable Brightspace package; GitHub evidence as a supplement |

> **Important:** This milestone extends your *own* semester application. Do not submit the `Category`/`Announcement` reference exercises as a substitute for project-specific functionality. Preserve your submitted Milestone 01 Git tag, exported Docker image, and evidence unchanged.

## 1. Overview

### Purpose

Milestone 01 established the data model, ORM foundation, PostgreSQL persistence, and reproducible Docker deployment. In Milestone 02 you will demonstrate that the same application now **supports complete user-facing data operations**, answers meaningful data questions, **enforces business rules**, and preserves **transactional integrity** when a workflow succeeds or fails.

### Why this matters

A working data-driven application must do more than store rows. It must allow appropriate users to manipulate records, validate input, reject invalid operations, protect related changes, and produce evidence that the database remains consistent. This assessment evaluates those capabilities together in an independently reproducible application.

### Learning outcomes assessed

- **LO1:** Implement a Data Access Layer, using for example Entity Framework, to integrate application development with the associated database platform’s data model.
- **LO2 (supporting):** Create and manage a data connection.
- **LO3:** Use a language-specific programming interface, for example ADO.NET, to exchange information with the database.
- **LO4:** Manipulate data within the application.
- **LO5:** Exercise application level transactional control by committing application-originated change in data sets at timings appropriate to the scenario.
- **LO6:** Develop professionalism by receiving specifications, developing and deploying solutions in a project managed context.
- **LO7 (supporting):** Enhance your professional portfolio by integrating selected course assignment/project pieces.
- **LO8 (supporting):** Produce professional level communication documents and presentations using an office software suite.

## 2. Prior knowledge and project continuity

Use the Django/PostgreSQL project from Milestone 01. Your implementation should reflect:

| Workshop | Capability to transfer into your project |
|---|---|
| WS06 | Complete Django CRUD views, forms, templates and validation |
| WS07 | Useful filtering/searching, relationship queries, and aggregation or other advanced ORM operations |
| WS08 | Multi-write atomic transaction, failed-operation rollback, integrity testing |
| WS09 | Reusable service function, business rules, validation, error presentation, automated tests |

Before starting, confirm the Milestone 01 tag and exported image remain intact. Work on your active project branch; record the starting and final commit IDs.

## 3. Required project implementation

### Requirement A — Functional CRUD interface

Provide a user-facing Create, Read/List, Update, and Delete workflow for at least **one meaningful primary project entity**. Use Django views, URLs, forms, and templates (or a documented equivalent project interface). The four operations must persist correctly in PostgreSQL. Demonstrate both a valid operation and an invalid/rejected operation. Deletion must follow an intentional relationship/deletion policy; do not bypass protections just to satisfy CRUD.

**Evidence:** Four distinct operations, relevant source locations, and before/after records or screenshots showing persistent results.

### Requirement B — Advanced ORM and useful data retrieval

Implement at least **two project-specific data operations**, including:

1. One **user-controlled search or filter** with appropriate validation of allowed fields or choices; and
2. One **relationship-aware query, aggregation, annotation, or equivalent advanced ORM operation** that answers a useful project question.

Explain the business purpose, the ORM methods used, and expected versus actual results. Use appropriate query optimization where relevant.

**Evidence:** Code, input and output examples, and one verification test or reproducible check for each operation.

### Requirement C — Business workflow and acceptance criteria

Define **one meaningful project-specific business workflow** beyond a trivial single-field edit. Write at least **three testable acceptance criteria**, including successful operation, invalid input, and rejected business rule. Implement a reusable application service (or clearly documented equivalent separation of concerns) that uses the ORM and validates rules server-side. Integrate it with an entry point (form/view or documented API endpoint) and show useful feedback for rejected operations.

**Evidence:** Acceptance-criteria table, service source, interface integration, success/rejection demonstration, and tests.

### Requirement D — Transactional integrity

Demonstrate **one genuinely multi-write business operation** involving two or more related persistent changes. Use an appropriate `transaction.atomic()` boundary so the operation either commits all related writes or none. Test both the success and forced-failure paths, and verify that relevant database state is unchanged after rollback.

This may be the workflow in Requirement C if it naturally involves multiple writes. If your main workflow is single-write, implement a second realistic multi-write workflow; the WS08 sample alone is not sufficient project evidence. Explain the transaction boundary and why the writes belong together.

**Evidence:** Code, passing automated tests, and before/after database-state proof for success and failure.

### Requirement E — Validation, constraints, concurrency and access review

Apply appropriate form/model/service validation and database constraints for your project rules. Explain at least **one concurrency risk** (for example, two requests passing a duplicate check) and how a database constraint, locking strategy, or other suitable safeguard addresses it. Distinguish **authorization** from validation. Where the project includes user accounts or restricted operations, enforce access server-side; otherwise document the access-control limitation honestly.

**Evidence:** Rule-to-enforcement mapping, one invalid-input demonstration, concurrency explanation, and applicable tests.

### Requirement F — Automated testing and troubleshooting

Provide a repeatable Django test suite covering at least these **six distinct behaviours**:

1. Successful create or update through a meaningful application path;
2. Successful retrieval/search/filter result;
3. Rejection of invalid input;
4. Rejection of a business-rule violation;
5. Successful multi-write transaction; and
6. Forced-failure rollback with unchanged persistent state.

Additional tests for CRUD deletion, relationship protection, and authorization are encouraged. Document a defect found or intentionally introduced, how you diagnosed it, and how the corrected test passed. Tests must run against the configured test database without deleting your development database.

**Evidence:** Test files, exact run command, passing test output, and defect log.

### Requirement G — Reproducible deployment and handoff

Package the updated Django application as a **new** Docker image (do not overwrite the Milestone 01 archive). Use a new tag, e.g. `dbas3200-m2:1.0`, and export it as `milestone2-image.tar.gz` or `.tar`. Supply `compose.assessment.yaml` that starts the **saved image** using `image:` rather than `build:` and does not bind-mount your source over the image contents. Supply `.env.example` with placeholders only, a safe synthetic-data seed procedure, and a README with exact load/start/migrate/test/verify commands.

The instructor must be able to extract the package, load the image, start PostgreSQL and Django, apply migrations, seed synthetic records, run the tests, and exercise the required functionality without your private GitHub repository or development directory. Do **not** include a PostgreSQL image or volume dump.

**Evidence:** Image export/load and independent-start commands and outputs, matching image tag, working assessment Compose configuration.

## 4. Student checkpoints

| Checkpoint | Demonstration | Evidence |
|---|---|---|
| C0 — Baseline | Confirm preserved Milestone 01 tag/image and current project state | Git IDs, Docker status |
| C1 — CRUD | Create, list, update, delete project records | Screenshots, code and PostgreSQL verification |
| C2 — ORM | Search/filter plus relationship-aware or aggregate query | Query and expected/actual output |
| C3 — Business rule | Successful and rejected service-driven workflow | Acceptance criteria, UI/API evidence |
| C4 — Transaction | Successful multi-write and forced rollback | Automated tests, before/after state |
| C5 — QA | All six minimum behaviours pass; defect resolved | Test output, defect log |
| C6 — Handoff | Load saved image and start assessment Compose without rebuild | Commands, logs, screenshots |

## 5. Submission to Brightspace

**Submit a complete portable package. GitHub links are supplementary, not a substitute for the files required for independent grading.**

| ID | Required file | Contents |
|---|---|---|
| D1 | `DBAS3200_M2_Project_Report.pdf` **or** `.docx` | Overview, change summary since M1, requirements/acceptance criteria, CRUD evidence, ORM results, business workflow, transaction/rollback evidence, tests, concurrency/access review, reflection |
| D2 | `DBAS3200_M2_Source.zip` | Django source, committed migrations, tests, Dockerfile, requirements, `.dockerignore`, `.env.example`, `compose.assessment.yaml`, README, seed script, `docs/` evidence; no secrets |
| D3 | `milestone2-image.tar.gz` **or** `.tar` | Exported, loadable updated Django application image with documented tag |
| D4 | `README.md` inside D2 | Exact setup, image load, startup, migration, seed, test, demo, shutdown, and known limitations |
| D5 | `docs/` inside D2 | Acceptance criteria, test results, evidence screenshots, defect log, Git commit IDs, brief reflection |

**Security and integrity:** Do not submit `.env`, API keys, passwords, database volumes, virtual environments, real personal/customer data, or local caches. Use synthetic records only. Check Brightspace's file-size limit in advance; arrange an instructor-approved alternative if the image archive exceeds it. Do not substitute screenshots for a required executable artifact.

### Suggested report headings

1. Project Overview and Milestone 01 Continuity
2. CRUD Operations and Data Persistence
3. Advanced ORM and Business Questions
4. Business Workflow and Acceptance Criteria
5. Validation, Constraints and Authorization
6. Multi-Write Transaction and Rollback Verification
7. Automated Testing, Defect and Resolution
8. Docker Image Export and Independent Deployment
9. Reflection, Portfolio Evidence and Next Steps

## 6. Instructor evaluation rubric — 100 points

| Criterion | Points | Full-credit evidence / grading breakdown |
|---|---:|---|
| **1. Functional CRUD and interface** | **20** | Create/read/update/delete implemented and usable (12); valid/invalid form behaviour (4); PostgreSQL persistence and relationship-safe deletion (4) |
| **2. Advanced ORM and useful data retrieval** | **15** | User-controlled validated search/filter (6); meaningful relationship-aware or aggregate operation (6); correct results and explanation (3) |
| **3. Business workflow, service and validation** | **20** | Three testable acceptance criteria (4); reusable service and appropriate separation (6); server-side business validation (6); successful/rejected interface feedback (4) |
| **4. Transactional integrity and concurrency** | **20** | Genuine multi-write atomic workflow (8); successful commit and failed rollback proven with state assertions (8); concurrency risk and appropriate safeguard (4) |
| **5. Automated tests and troubleshooting** | **15** | Six required behaviours tested and passing (9); meaningful assertions and test isolation (3); documented defect, diagnosis and correction (3) |
| **6. Reproducible packaging and professional evidence** | **10** | New exported image and no-build/no-source-mount assessment deployment (5); safe complete source/README/report/evidence package (3); preserved M1 history, Git traceability and reflection (2) |
| **TOTAL** | **100** | **Proposed course weighting: 10%, subject to instructor confirmation** |

### Grading guidance

Award points for **demonstrated, verifiable behaviour**, not just screenshots or code that appears plausible. Partial credit is available within each rubric criterion when evidence is incomplete but functionality is demonstrated. A feature that cannot be run or verified may receive limited credit. Reused workshop sample functionality without adaptation to the student's project does not satisfy the project-specific criteria. Do not double-count quiz or workshop worksheet completion as milestone points.

## 7. Instructor independent verification protocol

1. Check for all required files, safe `.env.example`, and no committed credentials.
2. Inspect the project report and compare claimed requirements with the submitted source.
3. Extract D2 into a clean directory; create a local `.env` with development-only values based on `.env.example`.
4. Load D3: `docker load -i milestone2-image.tar.gz` (or the supplied `.tar`), and inspect the reported image tag.
5. Start with `docker compose -f compose.assessment.yaml up -d --no-build`. Confirm the Django service uses the saved `image:` and **does not** use `build:` or a source bind mount.
6. Run Django `check`, `migrate`, and `makemigrations --check --dry-run` inside the running Django service; follow the submitted seed procedure.
7. Run the submitted automated tests against the test database and inspect the output.
8. Demonstrate CRUD, the two advanced ORM operations, accepted/rejected business rules, and transaction rollback. Verify persistent state through the ORM or PostgreSQL.
9. Evaluate the concurrency safeguard and authorization claims; record any documented limitations.
10. Apply the 100-point rubric and provide specific feedback.

**Environment note:** Students should document CPU architecture and image compatibility, especially where Windows/WSL2, macOS, or Linux hosts differ. If the archive exceeds the Brightspace limit, use an instructor-approved transfer arrangement before the deadline.

## 8. Student reflection

Respond briefly in your report:

1. Which application rule most directly protects your data, and how did you verify it?
2. What did the rollback test prove about the state of your database?
3. What design decision improved maintainability or testability after WS09?
4. What functionality remains for Milestone 03 and the final project?

## 9. Completion standard

Milestone 02 is complete when the instructor can independently run the submitted application, demonstrate its project-specific CRUD and advanced ORM operations, observe valid and rejected service-driven workflows, and verify that a failed multi-write transaction leaves persistent data unchanged.

**Next:** Milestone 03 will focus on broader quality assurance, reliability, and deployment readiness. Its separate specification will establish any additional requirements.

# DBAS 3200 — Milestone 03: Quality Assurance & Deployment Readiness

**Formal student assessment and 100-point rubric**

**Course:** DBAS 3200 — Data-Driven Application Programming  
**Term:** Fall 2026  
**Instructor:** Davis Boudreau  
**Technology:** Django, Python, PostgreSQL, Docker Compose, Git/GitHub  
**Assessment category:** Projects and Milestones — 40% of course grade  
**Assignment score:** 100 points  
**Due date:** To be confirmed in Brightspace  
**Proposed course weighting:** 10% — **pending instructor approval**  

> **Continuity and security:** Extend your own semester application. Preserve the submitted Milestone 1 and Milestone 2 Git tags, image archives, and evidence. Use synthetic data. Do not submit real `.env` files, passwords, secret keys, personal data, or database volumes. A controlled deployment demonstration is not a public production deployment.


## 1. Purpose and assessment boundary

Milestone 3 assesses whether another developer or instructor can **verify, diagnose, recover, and reproduce** the application built for Milestone 2. It does **not** regrade the earlier CRUD and transaction implementation as new work; those features provide the test subject. Focus on WS10 testing and reliability and the WS11 deployment-readiness practices. The Final Project will separately assess the complete application, documentation, portfolio and presentation.

**Learning outcomes:** Primarily LO2 (connections), LO5 (transactional control), LO6 (professional project delivery), LO8 (professional communication); supporting LO1, LO3 and LO4.

## 2. Required project work

### A. Automated QA suite

1. Maintain a **minimum of eight meaningful automated tests** using Django's test framework, including tests for a valid operation, invalid form or model data, service-level business rule rejection, an authorized and an unauthorized request, database constraints, and transaction success/failure.
2. Include **at least two failure-path tests** asserting that persisted database state remains unchanged after a rejected or failed operation. Use the project's actual models and workflow; avoid tests that merely assert that a page exists.
3. Run the suite against an isolated test database. Record the command, test count, pass/fail results and a Git commit SHA. Document any test that is skipped or failing.
4. Add one regression test associated with a real or deliberately introduced and then corrected defect.

### B. Debugging and controlled reliability exercise

1. Maintain a **defect log** with symptom, reproduction steps, root cause, fix, regression test and commit reference.
2. Demonstrate a **controlled PostgreSQL interruption** in a development/demo environment only. Record what the application displays or logs, how you diagnose the issue, and how the service recovers after PostgreSQL restarts.
3. Verify database records are still present after recovery. Do not delete volumes or use destructive cleanup commands.
4. Record a realistic limitation and its operational impact.

### C. Reproducible release candidate

1. Provide `README.md`, `.env.example`, committed migrations, dependencies, a Dockerfile, and a Compose assessment configuration with documented image and service names.
2. Build and **export a new application image** as a loadable `.tar` or `.tar.gz` archive. Provide the image tag and SHA/image ID.
3. Demonstrate a clean, independent startup with `docker load` and `docker compose -f compose.assessment.yaml up -d --no-build`. The assessment configuration must use `image:` without a required `build:` step or source bind mount.
4. Run Django system checks, migrations, migration-drift checks and automated tests. Supply safe synthetic seed data or a repeatable fixture procedure.
5. Prove PostgreSQL persistence after replacing/rebuilding the web container without deleting the database volume.
6. Explain that an application image archive is **not** a database backup.

### D. Operations documentation

Provide `docs/qa-runbook.md`, `docs/operations-runbook.md`, `docs/deployment-checklist.md`, `docs/release-manifest.md`, and `docs/defect-log.md` (equivalent filenames accepted). Include prerequisites, startup, verification, tests, diagnosis, controlled recovery, safe shutdown, expected output, known issues and escalation guidance. Include an architecture diagram showing browser, Django, PostgreSQL, connections and persistent storage.

## 3. Required student checkpoints

- **Checkpoint 1 — Test evidence:** Run eight or more project-specific tests and explain two rollback/unchanged-state assertions.
- **Checkpoint 2 — Defect evidence:** Reproduce a defect, fix it, and rerun the regression test.
- **Checkpoint 3 — Recovery evidence:** Reproduce a database outage and document verified recovery without data loss.
- **Checkpoint 4 — Reproducibility:** Demonstrate the image loads and the application starts without building from source or depending on a host source directory.
- **Checkpoint 5 — Release audit:** Show documented limitations, a commit SHA, new release tag, and preserved earlier milestones.

## 4. Brightspace submission

Submit a **complete portable package**. GitHub links are supplemental evidence, not substitutes for required files.

| ID | Required artifact | Contents |
|---|---|---|
| D1 | `DBAS3200_M3_QA_Report.pdf` or `.docx` | QA strategy, test matrix and output, defect log, recovery narrative, persistence verification, release-readiness judgement, reflection |
| D2 | `DBAS3200_M3_Source.zip` | Django source, migrations, tests, Dockerfile, requirements, `.env.example`, `compose.assessment.yaml`, README and documentation; no secrets |
| D3 | `milestone3-image.tar` or `.tar.gz` | Loadable, updated Django application image, documented tag |
| D4 | `docs/` in D2 | QA/operations runbooks, architecture, release manifest, defect evidence, safe screenshots/log excerpts |
| D5 | Submission text | GitHub repository URL, new commit SHA, new tag, known limitations |

**Image size:** Check Brightspace upload limits before the deadline and arrange an instructor-approved alternative if necessary. Do not include database volumes, real credentials or personal information.

## 5. Evaluation rubric — 100 points

| Criterion | Points | Full-credit evidence / breakdown |
|---|---:|---|
| **1. Automated QA coverage and correctness** | **30** | Eight meaningful project-specific tests and coverage of specified behaviors (16); two persisted-state failure assertions (8); isolated and repeatable test execution with clear results (6) |
| **2. Defect diagnosis and regression verification** | **15** | Reproducible defect and root cause (6); documented fix and Git evidence (5); passing regression test (4) |
| **3. Database outage, recovery and persistence** | **20** | Safe controlled outage and diagnosis (7); documented recovery procedure (7); verified retained data and explanation (6) |
| **4. Portable release and independent startup** | **20** | New loadable image and no-build/no-source-mount deployment (10); migrations/checks/seed/test verification (6); persistent storage verification (4) |
| **5. QA runbook, release documentation and traceability** | **15** | Complete, accurate runbooks and architecture (8); release manifest, limitations and traceable Git evidence (5); earlier milestone preservation (2) |
| **TOTAL** | **100** | **Proposed weighting: 10%, pending instructor approval** |

### Performance interpretation

**A — Advanced:** independently reproducible, thoroughly verified and clearly explained; **P — Proficient:** requirements met with minor gaps; **T — Transitional:** partial verification or support required; **F — Foundational:** major reliability or documentation gaps; **R — Requires improvement:** insufficient verifiable evidence. These descriptors guide feedback; rubric points determine the grade.

## 6. Instructor independent verification

1. Inspect the submitted source and ensure no secrets or real personal data are present.
2. Verify the test matrix against the actual tests and run the documented test command.
3. Inspect both persisted-state failure assertions and the defect/regression evidence.
4. Rehearse or inspect recorded safe outage/recovery steps; never remove PostgreSQL volumes to test recovery.
5. Load the exported image, start the assessment Compose stack with `--no-build`, apply migrations and seed data, then verify a real workflow.
6. Rebuild/recreate the web service only and verify PostgreSQL data remains intact.
7. Confirm the runbook, architecture diagram, manifest, commit SHA, and preserved historical milestone tags.
8. Apply the five criteria without awarding points for merely repeating previously graded Milestone 2 functionality.

## 7. Student reflection

1. Which failure scenario did your tests reveal or prevent?
2. What evidence demonstrates that an interrupted operation leaves the database in a safe state?
3. What can a new operator recover using your runbook without your help?
4. What must be improved before a genuine public production deployment?

## 8. Completion standard

Milestone 3 is complete when an independent reviewer can run the submitted tests, verify rejected-operation integrity, follow the recovery instructions, and start the packaged application from the submitted image without hidden dependencies. This is a **quality and readiness checkpoint**, not the final portfolio presentation.

# QA Runbook

## Purpose

This document describes the steps used to verify that the application is functioning correctly.

## Environment

- Docker Compose
- Django 5.2.20
- PostgreSQL 16

## Verification Steps

### 1. Start the Application

```bash
docker compose up -d
```

### 2. Verify Docker Services

```bash
docker compose ps
```

Expected result:

- web container running
- db container running

### 3. Run Django Checks

```bash
docker compose exec web python manage.py check
```

Expected result:

```text
System check identified no issues.
```

### 4. Run Automated Tests

```bash
docker compose exec web python manage.py test core
```

Expected result:

```text
Ran 24 tests

OK
```

### 5. Verify CRUD Operations

- Create announcement
- View announcement
- Edit announcement
- Delete announcement

### 6. Verify Search and Filtering

- Search for "update"
- Filter by category
- Confirm expected results are displayed

### 7. Verify Service Layer

Create an announcement using the service workflow and verify that validation rules are enforced.

### 8. Verify Transactions

Run allocation transfer tests and verify rollback occurs when invalid transfers are attempted.

## Result

All verification activities completed successfully.
# Operations Runbook

## Purpose

This document provides instructions for starting, testing, and troubleshooting the application.

## Prerequisites

- Docker Desktop installed
- Docker Compose available
- Project repository cloned
- Environment variables configured

## Starting the Application

```bash
docker compose up -d --build
```

Verify services:

```bash
docker compose ps
```

## Running Database Migrations

```bash
docker compose exec web python manage.py migrate
```

## Verifying Application Health

Run:

```bash
docker compose exec web python manage.py check
docker compose exec web python manage.py test
```

Open:

```text
http://localhost:8000/announcements/
```

## Viewing Logs

Application logs:

```bash
docker compose logs --tail=100 web
```

Database logs:

```bash
docker compose logs --tail=100 db
```

## Restarting the Web Service

```bash
docker compose up -d --build --no-deps web
```

## Stopping the Application

```bash
docker compose down
```

## Known Issues

The application currently uses development settings and is not configured for public production deployment. Deployment checklist warnings identify areas that would require improvement before production use.
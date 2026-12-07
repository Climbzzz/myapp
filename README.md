# DBAS 3200 Django MyApp

## Run the application

```bash
docker compose up -d
docker compose exec web python manage.py migrate
docker compose exec web python manage.py check
```

Open `http://localhost:8000/` for the existing home page or
`http://localhost:8000/announcements/` for the announcement CRUD interface.

## Workshop 06 CRUD

The `core` app provides validated create and update forms for announcements.
Announcement records can be read, created, edited, and deleted through
the Django generic views. Deletion uses a confirmation page and only occurs
on POST.

The announcement list uses `select_related("category")` to avoid an additional
category query for every announcement. Categories use `PROTECT`, preventing
deletion of a category that is referenced by announcements.

## Test

```bash
docker compose exec web python manage.py test core
```

The test database is isolated from the normal application database.

## Workshop 07 advanced queries

The announcement list supports case-insensitive title/message search,
category filtering, and pagination. Invalid category values return no
announcements.

Create the repeatable workshop dataset:

```bash
docker compose exec web python manage.py seed_ws07
```

The command is repeatable and reports only newly created announcements.

# Architecture

## Problem and users

MyApp manages announcements and allocation records for local demonstration
users. Intended users include application operators who create and manage
announcements and categories and administrators who inspect database-backed
workflows.

## Components

```mermaid
flowchart LR
    Browser[User browser] --> Django[Django view and form]
    Django --> Auth[Authentication]
    Django --> Service[Application service]
    Service --> Rules[Validation and business rules]
    Service --> ORM[Django ORM]
    ORM --> PostgreSQL[(PostgreSQL)]
```

## Persistence

- `Category`: category name and related announcements
- `Announcement`: category, title, message, and creation timestamp
- `AllocationPool`: pool name and available quantity
- `AllocationTransfer`: source, destination, quantity, and timestamp
- `AnnouncementMove`: announcement, source category, destination category,
  and timestamp

## CRUD request path

Browser POST -> `core/urls.py` -> `AnnouncementCreateView` or
`announcement_create_service` -> `AnnouncementForm` or
`AnnouncementCreateForm` -> Django ORM/service -> PostgreSQL -> redirect.

## Validation and authorization

- Form validation normalizes and rejects malformed user input.
- Model `full_clean()` validates model values.
- Application services enforce duplicate, availability, and workflow rules.
- Database constraints protect positive quantities and distinct transfer pools
  and move categories.
- The WS09 service-backed create view requires authentication.

## Transaction boundaries

Allocation transfers update both pool balances and create one
`AllocationTransfer` inside `transaction.atomic()`. Announcement moves update
the category and create `AnnouncementMove` audit history inside
`transaction.atomic()`. Exceptions leave all related state unchanged.

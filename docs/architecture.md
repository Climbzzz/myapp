# Architecture

## Application Overview

The DBAS 3200 myapp project is a Django and PostgreSQL application used to manage announcements. Users can create, view, edit, delete, search, and filter announcements through a web interface.

## Intended Users

The application is designed for users who need a simple way to manage announcement information and organize records by category.

## System Components

```mermaid
flowchart LR
    A[Web Browser] --> B[Django Views]
    B --> C[Application Services]
    C --> D[Django ORM]
    D --> E[(PostgreSQL Database)]
```

The browser sends requests to Django views. The views call application services where business rules are enforced. Django ORM communicates with PostgreSQL to store and retrieve data.

## Main Entities

### Category
Stores the category name assigned to announcements.

### Announcement
Stores the title, message, and category information for each announcement.

### AllocationPool
Stores available allocation values used during transaction exercises.

### AllocationTransfer
Stores transfer history and transaction records.

## Example Request Path

When a user creates an announcement:

1. The user completes the form in the browser.
2. Django receives the request.
3. Validation rules are executed.
4. The service layer processes business logic.
5. Django ORM creates the database record.
6. PostgreSQL stores the data.
7. The updated announcement list is displayed.

## Business Rules and Transactions

Business rules are enforced in the application service layer. Transactional operations use `transaction.atomic()` to ensure all related updates succeed together or fail together.

## Data Persistence

All application data is stored in PostgreSQL. Docker volumes are used so the data remains available even if the web container is rebuilt.

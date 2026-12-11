# StayEasy Hotel Reservation System

## Problem Statement

Many small hotels need a simple way to manage room bookings, guest information, and reservations. This project will provide a centralized system that allows hotel staff to manage reservations and room availability using a web application backed by a PostgreSQL database.

## Intended Users

- Hotel Staff
- Hotel Managers

## Main Use Cases

1. Create a reservation
2. View reservations
3. Manage rooms
4. View guest information
5. Cancel reservations

## Business Rules

1. Every reservation must be assigned to an existing room.
2. Room numbers must be unique.
3. Check-out dates must occur after check-in dates.
4. A guest may have multiple reservations.
5. A room cannot be double-booked for overlapping reservation dates.

## Entities

### Guest
Stores guest contact information.

### Room
Stores room details and pricing information.

### Reservation
Stores booking information and relationships between guests and rooms.

## ERD

```mermaid
erDiagram
    GUEST ||--o{ RESERVATION : makes
    ROOM ||--o{ RESERVATION : assigned_to

    GUEST {
        int id PK
        string first_name
        string last_name
        string email
        string phone
    }

    ROOM {
        int id PK
        string room_number
        string room_type
        decimal nightly_rate
    }

    RESERVATION {
        int id PK
        int guest_id FK
        int room_id FK
        date check_in
        date check_out
        string status
    }
```

### Sample Data

#### Guests

| First Name | Last Name | Email |
|------------|-----------|--------|
| John | Smith | john@example.com |
| Sarah | Brown | sarah@example.com |

#### Rooms

| Room Number | Room Type | Nightly Rate |
|-------------|-----------|-------------|
| 101 | Standard | 149.99 |
| 202 | Deluxe | 229.99 |

#### Reservations

| Guest | Room | Check-In | Check-Out |
|---------|---------|-----------|-----------|
| John Smith | 101 | 2027-01-10 | 2027-01-15 |
| Sarah Brown | 202 | 2027-01-12 | 2027-01-14 |

## Functional Requirements

The system shall:

1. Allow staff to create guest records.
2. Allow staff to manage room records.
3. Allow staff to create reservations.
4. Allow staff to view reservation information.
5. Allow staff to cancel reservations.
6. Store reservation information in a PostgreSQL database.

## Non-Functional Requirements

1. The application shall use PostgreSQL for persistent data storage.
2. The application shall be accessible through a web browser.
3. The application shall maintain data integrity through foreign key relationships.
4. The application shall support deployment using Docker Compose.
5. The system shall provide reliable storage of reservation information.

### Assumptions

- A reservation is associated with one guest and one room.
- Room numbers are unique throughout the hotel.
- A guest may have multiple reservations over time.
- Staff members manage reservations on behalf of guests.
- Reservations cannot have a check-out date that occurs before the check-in date.

### Relationship Explanation

A guest can have multiple reservations, but each reservation belongs to a single guest.

A room can appear in multiple reservations over time, but each reservation is assigned to one room.

The Reservation entity acts as the connection between guests and rooms.

## Reflection

Designing the database structure before building the application helped identify the relationships between guests, rooms, and reservations. The ERD made it easier to visualize how data will be connected and how business rules will be enforced.

One challenge was deciding which entities should be stored separately and how reservations should connect guests and rooms. Using foreign keys provides a clear relationship structure while maintaining data integrity.

In future milestones, I plan to implement these models in Django and build reservation management functionality around them.
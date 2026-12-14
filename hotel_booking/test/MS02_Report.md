# DBAS 3200 - Milestone 2
## StayEasy Hotel Reservation System
### Application Integration and Transactional Data Operations

**Student:** Tyrell Rafuse  
**Project:** StayEasy Hotel Reservation System  
**Course:** DBAS 3200  
**Date:** December 14, 2026

---

## 1. Project Overview

For Milestone 2, I continued working on my StayEasy Hotel Reservation System from Milestone 1.

The goal of this project is to create a simple hotel booking application that allows hotel staff to manage guests, rooms, and reservations without having to keep track of everything manually.

During Milestone 1, I focused on planning the database and creating the ERD. For Milestone 2, I started implementing the actual application using Django, PostgreSQL, and Docker.

The application now allows users to create, view, edit, cancel, search, and filter hotel reservations.

I also added validation rules, database transactions, and automated tests to make sure the application works correctly.

---

## 2. Technologies Used

The following technologies were used throughout the project:

| Technology | Purpose |
|------------|---------|
| Python | Application programming |
| Django | Web application framework |
| PostgreSQL | Database management |
| Docker | Running the application and database |
| Docker Compose | Managing the containers |
| HTML | Creating the application pages |
| Django ORM | Working with database records |
| VS Code | Writing and editing code |
| GitHub | Version control and storing the project |

Using Docker made it easier to keep Django and PostgreSQL running together without having to configure everything separately.

---

## 3. Database Design

The database was originally designed during Milestone 1 with three main models:

- Guest
- Room
- Reservation

During Milestone 2, I added another model called ReservationLog to record when reservations are created.

### Guest Model

The Guest model stores information about hotel guests.

Fields include:

- ID
- First name
- Last name
- Email
- Phone number

Each guest can have multiple reservations.

### Room Model

The Room model stores information about the hotel's rooms.

Fields include:

- ID
- Room number
- Room type
- Nightly rate

Room numbers must be unique so that two rooms cannot have the same number.

### Reservation Model

The Reservation model connects guests to rooms.

Fields include:

- ID
- Guest
- Room
- Check-in date
- Check-out date
- Reservation status

Each reservation belongs to one guest and one room.

### ReservationLog Model

The ReservationLog model was added during Milestone 2.

It stores:

- ID
- Reservation
- Action
- Date and time

This model records booking activity and is used to demonstrate database transactions.

---

## 4. Updated Entity Relationship Diagram

The updated database contains four related entities.

```mermaid
erDiagram
    GUEST ||--o{ RESERVATION : makes
    ROOM ||--o{ RESERVATION : has
    RESERVATION ||--o{ RESERVATION_LOG : records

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

    RESERVATION_LOG {
        int id PK
        int reservation_id FK
        string action
        datetime created_at
    }
```

### Relationship Explanation

A guest can make multiple reservations, but each reservation belongs to one guest.

A room can have multiple reservations over time, but each reservation is connected to one room.

Each reservation can also have multiple log entries to record actions performed on it.

These relationships are managed using Django ForeignKey fields.

---

## 5. CRUD Functionality

One of the main requirements for Milestone 2 was implementing CRUD operations.

CRUD stands for Create, Read, Update, and Delete.

For my application, I implemented the following features.

### Create Reservations

Users can create reservations through a form.

The form allows staff to select:

- Guest
- Room
- Check-in date
- Check-out date

When the form is submitted, the application checks whether the reservation is valid before saving it.

### Read Reservations

I created a reservation list page that displays existing bookings.

The page shows:

- Guest name
- Room number
- Check-in date
- Check-out date
- Booking status

This allows hotel staff to quickly review reservations.

### Update Reservations

Users can edit existing reservations by clicking the Edit button.

The edit form automatically displays the reservation's current information.

After making changes, users can save the updated reservation.

The application also checks for invalid dates and overlapping reservations when editing.

### Cancel Reservations

Instead of permanently deleting reservations, I implemented a cancellation feature.

When a reservation is cancelled, its status changes from Booked to Cancelled.

The reservation remains in the database so hotel staff can still view its history.

I chose this approach because keeping cancelled reservations is more useful than permanently deleting them.

---

## 6. Search and Filtering

I added search and filtering functionality to the reservation list.

Users can search for reservations using:

- Guest first name
- Guest last name
- Room number

I also added a status filter with the following options:

- All statuses
- Booked
- Cancelled

Both features can be used together.

For example, searching for John and selecting Booked only displays John Smith's active reservations.

### Django ORM Implementation

The search feature uses Django Q objects.

Example:

```python
reservations = reservations.filter(
    Q(guest__first_name__icontains=search) |
    Q(guest__last_name__icontains=search) |
    Q(room__room_number__icontains=search)
)
```

This allows the application to search multiple database fields using one query.

I also used:

```python
select_related("guest", "room")
```

This retrieves related guest and room information efficiently instead of making unnecessary database queries.

---

## 7. Business Rules and Validation

Several business rules were implemented to prevent invalid reservations.

### Rule 1: Valid Reservation Dates

The check-out date must be later than the check-in date.

If the check-out date is before or equal to the check-in date, the application rejects the reservation.

Example error:

```text
Check-out must be after check-in.
```

### Rule 2: Prevent Overlapping Reservations

A room cannot have two active reservations for overlapping dates.

Before creating a reservation, the application checks whether the selected room is already booked during the requested dates.

Example error:

```text
This room is already booked for those dates.
```

### Rule 3: Unique Room Numbers

Each hotel room must have a unique room number.

This is enforced through the Room model and PostgreSQL database constraints.

### Rule 4: Back-to-Back Reservations

A new guest can check in on the same day that another guest checks out.

For example:

- Reservation 1: February 1-5
- Reservation 2: February 5-8

These reservations are allowed because their dates do not overlap.

### Rule 5: Cancelled Reservations

Cancelled reservations remain in the database but are no longer treated as active bookings.

This allows the system to preserve booking history while making the room available again.

---

## 8. Application Service Layer

I created a service file called:

```text
hotel_booking/services.py
```

This file contains the create_reservation() function.

The purpose of the service layer is to keep important business rules separate from the views.

Instead of putting all the validation and database logic inside the web page code, the view calls the service.

The service is responsible for:

1. Checking reservation dates.
2. Checking room availability.
3. Creating the reservation.
4. Creating a reservation log.
5. Handling database transactions.

This makes the application easier to maintain and test.

---

## 9. Database Transactions

One of the main parts of Milestone 2 was implementing database transactions.

I used Django's transaction.atomic() to make sure related database operations were completed together.

When a reservation is created, the service performs two database writes:

1. Creates the reservation.
2. Creates a ReservationLog entry.

Both operations happen inside the same transaction.

### Successful Transaction

I tested creating a reservation for Room 303 from April 1-5, 2027.

The reservation was created successfully.

The results were:

```text
Booking: 7
Log: 1
```

This confirmed that both the reservation and its log entry were saved.

### Transaction Rollback

I also tested what happens when an error occurs during the transaction.

I added a test option called:

```python
fail_after_reservation=True
```

This deliberately raises an error after the reservation is created but before the log is saved.

The error displayed was:

```text
Simulated failure after reservation creation.
```

After the failure, I checked the database again.

Results:

```text
Reservations unchanged: True
Logs unchanged: True
```

This showed that Django successfully rolled back the transaction.

Even though the reservation was temporarily created during the operation, it was not permanently saved because the transaction failed.

This is important because it prevents incomplete or inconsistent database records.

---

## 10. Automated Testing

I created automated tests in:

```text
hotel_booking/tests.py
```

The tests verify that the reservation system behaves correctly.

### Test Cases

| Test | Purpose | Result |
|------|---------|--------|
| Valid reservation | Checks successful booking creation | Passed |
| Invalid dates | Rejects incorrect check-in/check-out dates | Passed |
| Overlapping reservation | Prevents double-booking | Passed |
| Back-to-back reservations | Allows same-day checkout and check-in | Passed |
| Duplicate room number | Checks unique room constraints | Passed |
| Reservation relationships | Verifies guest and room foreign keys | Passed |
| Reservation log | Confirms log creation | Passed |
| Transaction rollback | Confirms failed operations are rolled back | Passed |

### Test Command

```bash
docker compose exec web python manage.py test hotel_booking -v 2
```

### Test Results

```text
Found 8 test(s).

Ran 8 tests in 0.028s

OK
```

All eight automated tests passed successfully.

This helped confirm that the database relationships, business rules, and transaction logic were working correctly.

---

## 11. Manual Testing

Along with automated tests, I manually tested the application through the browser.

### Reservation Creation

I created reservations using the web form and confirmed they appeared in the reservation list.

### Reservation Editing

I edited an existing reservation and confirmed the updated dates appeared in the list.

### Reservation Cancellation

I cancelled a reservation and confirmed its status changed to Cancelled without deleting the record.

### Search and Filtering

I tested searching by guest name and filtering by reservation status.

For example, searching for John with the Booked filter displayed only John Smith's active reservations.

These tests confirmed that the application was working through the web interface.

---

## 12. Docker and PostgreSQL Integration

The application runs using Docker Compose.

The main services are:

- web: Runs the Django application.
- db: Runs the PostgreSQL database.

The database stores the guest, room, reservation, and reservation log records.

I used the following commands throughout development.

### Start the Application

```bash
docker compose up -d
```

### Check Containers

```bash
docker compose ps
```

### Apply Migrations

```bash
docker compose exec web python manage.py migrate
```

### Run Django Checks

```bash
docker compose exec web python manage.py check
```

### Run Automated Tests

```bash
docker compose exec web python manage.py test hotel_booking
```

Using Docker helped keep the application and database connected during development.

---

## 13. Problems Encountered

I ran into several issues while working on Milestone 2.

### Django Application Configuration

At first, Django could not recognize the hotel_booking application.

I fixed this by creating the required Django application files and registering the app in INSTALLED_APPS.

### URL Configuration

I encountered a NoReverseMatch error when adding the reservation pages.

This happened because some URL patterns were missing or placed in the wrong file.

I fixed the URL configuration and confirmed the pages loaded correctly.

### Template Location

Django could not find reservation_list.html because the template was stored in the wrong directory.

I moved it into:

```text
hotel_booking/templates/hotel_booking/
```

This fixed the TemplateDoesNotExist error.

### Python Indentation Errors

I encountered indentation errors while adding model methods and the ReservationLog model.

I corrected the indentation and reran Django checks and migrations.

### Database Transactions

I also had to test whether the reservation and log entries were handled together.

Using transaction.atomic() and a simulated failure helped me confirm that rollback was working correctly.

---

## 14. Screenshots and Evidence

The following screenshots should be included with the final report.

### Screenshot 1: Reservation List

Shows the main reservation page with existing hotel bookings.

![alt text](<Screenshot 2026-12-14 090540.png>)

### Screenshot 2: Create Reservation

Shows the form used to create a new hotel reservation.

![alt text](<Screenshot 2026-12-14 091240.png>)
![alt text](<Screenshot 2026-12-14 091254.png>)

### Screenshot 3: Edit Reservation

Shows the edit form with the existing reservation information.

![alt text](<Screenshot 2026-12-14 093158.png>)

### Screenshot 4: Search and Filtering

Shows the reservation list filtered by guest name and booking status.

![alt text](<Screenshot 2026-12-14 093027.png>)

### Screenshot 5: Automated Tests

Shows all eight automated tests passing.

![alt text](<Screenshot 2026-12-14 092839.png>)

### Screenshot 6: Transaction Rollback

Shows the simulated transaction failure and confirmation that database records remained unchanged.

![alt text](<Screenshot 2026-12-14 095201.png>)

---

## 15. Reflection

Milestone 2 helped me understand how the different parts of a Django application work together.

During Milestone 1, I mainly focused on planning the database structure. This milestone was more hands-on because I had to connect the models to actual web pages and make the reservation system work.

One of the biggest things I learned was how important validation is. Without checking dates and existing reservations, the application could allow the same room to be booked twice.

I also learned more about database transactions. Testing a simulated failure helped me understand why related database changes should be grouped together.

Some parts were frustrating, especially fixing URL errors, template locations, and Python indentation. However, working through those errors helped me become more comfortable troubleshooting Django applications.

I am happy with how the project has progressed because I now have a working hotel reservation system rather than just a database design.

For the next milestone, I would like to improve the appearance of the website, add more automated tests for the web pages, and improve the system's handling of simultaneous booking requests.

---

## 16. Conclusion

For Milestone 2, I successfully developed the main functionality of the StayEasy Hotel Reservation System.

The application now supports creating, viewing, editing, cancelling, searching, and filtering reservations.

I also implemented business-rule validation, database relationships, a service layer, and transaction handling.

All eight automated tests passed, and manual testing confirmed that the main web pages were working correctly.

Overall, this milestone helped me build on the database design from Milestone 1 and turn it into a working Django application.
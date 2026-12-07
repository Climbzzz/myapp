Architecture Discussion Questions
What should happen when a user submits a blank title?

The form should reject the submission and display a validation error. A blank title should never be saved to the database because the form and model validation should prevent invalid data from being stored.

What should happen when a user requests to delete an announcement using only a GET request?

The application should display the confirmation page only. The record should not be deleted. Deletion should occur only after a valid POST request is submitted.

Why should an application validate input even when the database has constraints?

Database constraints protect data integrity, but application validation provides immediate user feedback, catches errors earlier, improves usability, and reduces invalid requests reaching the database. Multiple layers of validation improve reliability and security.

Part B Predictions
Why is get_or_create() useful when a student repeats a setup exercise?

get_or_create() prevents duplicate records. If the category already exists, Django returns the existing record instead of creating another identical one. This makes the setup script safe to run multiple times.

Why do we check whether the announcement exists before inserting it?

We check first to avoid duplicate announcements being added every time the setup code runs. This keeps the database clean and predictable.

Part C Predictions
Predict whether a title of "Hi" will save.

No. The clean_title() method requires at least 5 characters. "Hi" contains only 2 characters and will trigger a validation error.

Predict whether a message containing only spaces will save.

No. The clean_message() method uses .strip(), which removes whitespace. The resulting string length is 0, which is less than the required 10 characters. A validation error will occur.

Checkpoint C
How does CreateView ultimately produce an INSERT without a handwritten SQL statement?

When a POST request is submitted:

CreateView receives the request.
AnnouncementForm validates the data.
The ModelForm creates an Announcement object.
form.save() is called.
Django ORM translates the object into an SQL INSERT statement.
PostgreSQL stores the new record.

The developer never writes SQL directly because the ORM generates it automatically.

Checkpoint D
Which URL displays the announcement list?
/announcements/


This maps to AnnouncementListView.

Which URL displays the edit form for record ID 1?
/announcements/1/edit/


This maps to AnnouncementUpdateView.

Part G Challenge
Try submitting only spaces as a message. What happens and which part of the code is responsible?

The form displays a validation error and refuses to save the record. The clean_message() method is responsible because it strips whitespace and requires a minimum length of 10 characters.

Part H Comparison
Does the data shown in the browser match the ORM and SQL query results?

Yes, it should. The browser, ORM, and PostgreSQL all access the same underlying database records. The browser gets its data through Django views and ORM queries, while direct SQL accesses the tables directly. All three methods should show the same data.

Part J Discussion
Why is protected deletion different from deleting an individual announcement?

Deleting an announcement removes a child record. Deleting a category could affect multiple announcements that reference it. The PROTECT rule prevents deletion of a category when related announcements still exist.

What risks arise when deleting related records without understanding foreign keys?

You may:

Create orphaned records
Break application relationships
Lose data unintentionally
Cause errors when querying related records
Violate database integrity rules

PROTECT helps prevent these problems.

Reflection Question Answers
1. How does a ModelForm reduce duplication between models, forms, and database operations?

A ModelForm automatically creates form fields from a Django model and handles validation and saving. This eliminates the need to define the same fields multiple times in models, forms, and database code.

2. What is the difference between a GET request and a POST request in this CRUD workflow?

GET requests retrieve data and display pages. POST requests submit data that changes the database, such as creating, updating, or deleting records.

3. Why must validation occur on the server even when the browser validates fields?

Browser validation can be bypassed by disabling JavaScript or sending requests manually. Server-side validation guarantees invalid data is rejected.

4. How does {% csrf_token %} contribute to security, and what does it not protect against?

CSRF tokens protect against Cross-Site Request Forgery attacks by ensuring form submissions originate from a trusted site.

They do not protect against:

Unauthorized users
Weak passwords
SQL injection
Poor access control

Authentication and authorization are still required.

5. How do the Django ORM and PostgreSQL work together when creating or editing an announcement?

The ORM translates Python objects and method calls into SQL commands. PostgreSQL executes those commands and stores or updates the data.

6. Why does select_related() matter when displaying a category for each announcement?

select_related() retrieves announcements and categories in a single query. This reduces database calls and avoids the N+1 query problem, improving performance.

7. What happens when a category referenced by announcements is deleted with PROTECT?

Django raises a ProtectedError, and the category is not deleted until all related announcements are removed or reassigned.

8. How do automated tests improve reliability compared with manually clicking through the application?

Automated tests:

Run consistently every time
Detect regressions quickly
Test expected behavior automatically
Save time during development
Provide evidence that features continue to work after changes

Manual testing is useful, but automated testing is more reliable for repeated verification.

9. Which part of this workshop would you reuse in your own semester project, and what would you change?

I would reuse:

ModelForms
CRUD views
Templates
URL routing
Automated tests

I would change:

The Announcement and Category models
Validation rules
Templates and styling
Business logic to match the semester project requirements

This allows the same CRUD architecture to support different application domains.

10. What error did you investigate, what evidence did you collect, and how did you resolve or explain it?

Example answer:

I investigated a NoReverseMatch error. The evidence included the Django error page and the URL configuration in core/urls.py. I compared the URL names with the names used in the templates and found a mismatch. After correcting the URL name, the application worked correctly. This demonstrated the importance of consistency between routes and template links.
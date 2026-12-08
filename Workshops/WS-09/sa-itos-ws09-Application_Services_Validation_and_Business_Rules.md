# DBAS 3200 — Data-Driven Application Programming

# Workshop 09 — Application Services, Validation & Business Rules

**Fall 2026 | Student Self-Guided Tutorial & Applied Workshop**

## Workshop Details

| Field | Details |
|---|---|
| Course | DBAS 3200 — Data-Driven Application Programming |
| Workshop | WS09 — Application Services, Validation & Business Rules |
| Instructor | Davis Boudreau |
| Suggested duration | 6–8 hours plus independent project integration |
| Learning environment | VS Code, Python, Django, PostgreSQL, Docker Compose, Git/GitHub |
| Starting point | Working Django/PostgreSQL application from WS03–WS08; existing CRUD and ORM query features |
| Learning mode | Self-guided concepts, guided practice, prediction, verification, independent application, reflection |
| Assessment | Workshop evidence according to the course workplan; supports Milestone 2 |
| Related knowledge assessment | Quiz 09 — Application Services, Validation & Business Rules |
| Submission | Commit and push work to GitHub; complete the worksheet; submit as directed in Brightspace |

> **Project context:** This workshop uses the familiar `Category` and `Announcement` models as a reference example. You will apply the same design to your **own semester application**. Do not overwrite or restructure your project simply to reproduce the reference model. Preserve the submitted Milestone 1 Git tag and exported Docker image. Continue development on your active project branch.

## 1. Overview

### Purpose

CRUD allows an application to create, retrieve, update, and delete records. Real applications also need to enforce rules: *Who can make a change? Is the data valid? Does the operation preserve the business process? What happens when the operation fails?* In WS09 you will organize those rules into a testable application service, connect the service to a Django form and view, and verify that invalid requests do not modify persistent data.

### Why this matters

Business rules scattered across views, templates, and model methods are hard to test and maintain. Separating validation, orchestration, and persistence helps prevent invalid state, makes failures easier to diagnose, and prepares your semester application for a defensible Milestone 2 demonstration.

### Learning objectives

By the end of WS09, you should be able to:

1. Distinguish input validation, domain/business rules, database constraints, and transaction boundaries.
2. Explain responsibilities of Django forms, models, views, and application services.
3. Implement a service function that applies business rules before persisting changes.
4. Use `full_clean()`, `ValidationError`, and database constraints appropriately.
5. Integrate a service with a Django form and POST-handling view while displaying useful error messages.
6. Apply `transaction.atomic()` when one business action changes multiple records.
7. Write tests for success, rejected input, duplicate operations, and unchanged database state after failure.
8. Transfer at least one meaningful, tested business workflow into the semester application.

### Course learning outcome alignment

- **LO1:** Implement a Data Access Layer using a suitable ORM.
- **LO2:** Create and manage a data connection (supporting context).
- **LO3:** Use a language-specific programming interface to exchange information with the database.
- **LO4:** Manipulate data within the application.
- **LO5:** Exercise application-level transactional control at appropriate times.
- **LO6:** Develop professionalism through specifications, implementation, verification, and project-managed work.
- **LO7–LO8:** Build portfolio evidence and professional technical documentation.

## 2. Prior Knowledge and Environment Check

You should have completed WS06 (CRUD), WS07 (advanced ORM), and WS08 (transactions and integrity). Review the corresponding workshop materials if needed.

From your project directory:

```bash
docker compose up -d --build
docker compose ps
docker compose exec web python manage.py check
docker compose exec web python manage.py showmigrations
```

If your Django service is not named `web`, substitute the actual Compose service name. Confirm that the application loads and that PostgreSQL is reachable. **Do not run `docker compose down -v`**: this can destroy data in named volumes. Never commit `.env` files or credentials.

**Checkpoint 0 — Starting state:** Record your current branch, latest commit, container status, migration status, and one working CRUD operation in the worksheet. Explain what will be preserved from Milestone 1.

## 3. Concepts and Theory

### 3.1 Four complementary layers of correctness

| Layer | Responsibility | Example |
|---|---|---|
| Form validation | Validate and normalize submitted input | Require a title and reject an invalid choice |
| Model validation | Validate an individual model instance | Reject a title that consists only of whitespace |
| Business/service validation | Enforce rules across a workflow or multiple objects | Prevent publishing to an inactive category |
| Database constraints | Protect stored data, including writes outside the form | Enforce unique category names or a check constraint |

No one layer replaces all the others. Django's `save()` does **not** automatically call `full_clean()`. Database constraints can raise `IntegrityError` and must be handled with appropriate transaction boundaries.

### 3.2 A service layer

A service is an ordinary Python function or module that coordinates a use case. It is not a required Django framework component. A useful flow is:

```mermaid
flowchart LR
    A[User submits form] --> B[View checks method and form]
    B --> C{Form valid?}
    C -->|No| D[Show field errors]
    C -->|Yes| E[Application service]
    E --> F{Business rules satisfied?}
    F -->|No| G[Show non-field error]
    F -->|Yes| H[Validate and save models]
    H --> I[Commit transaction]
    I --> J[Redirect after POST]
```

### 3.3 Validation versus authorization

Validation asks whether the data and action satisfy the application rules. Authorization asks whether this particular user is permitted to perform the action. They are different. The reference exercise focuses on validation; your project must also enforce appropriate authentication and authorization where applicable. Never rely on hiding a button as authorization.

### 3.4 Transaction scope

Use `transaction.atomic()` when a single business operation must either persist all related changes or persist none. Keep the block as short as practical. An exception must escape the atomic block (or be handled after it exits) for the expected rollback. Do not catch a database error *inside* an atomic block and then continue issuing queries in that broken transaction.

## 4. Guided Activity A — Define a Business Rule Before Coding

For the reference application, define a new use case:

> **Create an announcement** only when the selected category exists, the title is meaningful, the message is meaningful, and no other announcement in that category has the same normalized title (case-insensitive). Invalid requests must not create an announcement.

The category/title uniqueness rule is a **service-level rule** for this workshop. Without a matching database-level unique constraint, concurrent requests could still pass the check. We will investigate that limitation rather than pretending the rule is concurrency-safe.

**A1. Predict:** What should happen for each request?

| Request | Expected result | Why? |
|---|---|---|
| Valid category, new title, nonempty message | Create one announcement | All rules satisfied |
| Unknown category ID | Reject | Category does not exist |
| Title containing only spaces | Reject | Not meaningful |
| Same title with different capitalization in same category | Reject | Duplicate normalized title |
| Same title in a different category | Allow | Rule is scoped to category |

**Checkpoint A:** Complete the prediction table in your worksheet before running code.

## 5. Guided Activity B — Build a Reusable Application Service

The examples below assume the `core` Django app and the WS07 reference models:

```python
# core/models.py (reference only)
from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=80, unique=True)

    def __str__(self):
        return self.name

class Announcement(models.Model):
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="announcements"
    )
    title = models.CharField(max_length=120)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
```

If you already have these models, **do not recreate them**. If your model fields differ, adapt the service to your existing schema.

Create `core/services.py`:

```python
from django.core.exceptions import ValidationError
from django.db import transaction
from core.models import Announcement, Category


def create_announcement(*, category_id: int, title: str, message: str):
    """Create one validated announcement or raise ValidationError."""
    clean_title = title.strip()
    clean_message = message.strip()

    if not clean_title:
        raise ValidationError("An announcement title is required.")
    if not clean_message:
        raise ValidationError("An announcement message is required.")

    with transaction.atomic():
        try:
            category = Category.objects.get(pk=category_id)
        except (Category.DoesNotExist, ValueError, TypeError):
            raise ValidationError("Choose an existing category.")

        duplicate_exists = Announcement.objects.filter(
            category=category, title__iexact=clean_title
        ).exists()
        if duplicate_exists:
            raise ValidationError(
                "An announcement with this title already exists in the category."
            )

        announcement = Announcement(
            category=category, title=clean_title, message=clean_message
        )
        announcement.full_clean()
        announcement.save()
        return announcement
```

**Important design note:** `atomic()` makes the changes in this function all-or-nothing, but the application-level duplicate check is not a guarantee under concurrent requests. A production solution should use an appropriate database unique constraint for the exact rule, and handle any resulting `IntegrityError` outside the atomic block. We revisit this in Activity E.

**B1. Read the code:** Identify input normalization, business validation, ORM retrieval, model validation, persistence, and the transaction boundary.

**B2. Run a shell experiment:**

```bash
docker compose exec web python manage.py shell
```

```python
from core.models import Category, Announcement
from core.services import create_announcement
from django.core.exceptions import ValidationError

category, _ = Category.objects.get_or_create(name="WS09 Services")

# A unique title for your first run; change the suffix if needed.
record = create_announcement(
    category_id=category.pk,
    title="  WS09 Service Example  ",
    message="  A validated announcement.  ",
)
print(record.pk, repr(record.title), repr(record.message))

before = Announcement.objects.count()
try:
    create_announcement(
        category_id=category.pk,
        title="ws09 service example",
        message="Attempted duplicate",
    )
except ValidationError as exc:
    print(exc.messages)
after = Announcement.objects.count()
print("Before:", before, "After:", after)
```

On a first run with no existing matching record, the valid operation creates one announcement and strips whitespace. The second operation should be rejected and the total count should remain unchanged. If you rerun the entire example, the first creation will itself be rejected as a duplicate; adapt your test data or use automated tests for repeatability.

**Checkpoint B:** Record the successful primary key, stored title, duplicate error, and before/after counts. Explain why returning a successful HTTP response alone would not prove data integrity.

## 6. Guided Activity C — Integrate the Service with a Form and View

Create `core/forms.py` or add this form to the existing file:

```python
from django import forms
from core.models import Category


class AnnouncementCreateForm(forms.Form):
    category = forms.ModelChoiceField(queryset=Category.objects.all())
    title = forms.CharField(max_length=120)
    message = forms.CharField(widget=forms.Textarea)
```

A `ModelChoiceField` validates that the selected category exists and returns a `Category` instance in `cleaned_data`.

Add a view to `core/views.py` (retain your existing views):

```python
from django.core.exceptions import ValidationError
from django.shortcuts import render, redirect
from django.views.decorators.http import require_http_methods
from core.forms import AnnouncementCreateForm
from core.services import create_announcement


@require_http_methods(["GET", "POST"])
def announcement_create_service(request):
    form = AnnouncementCreateForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            create_announcement(
                category_id=form.cleaned_data["category"].pk,
                title=form.cleaned_data["title"],
                message=form.cleaned_data["message"],
            )
        except ValidationError as exc:
            for message in exc.messages:
                form.add_error(None, message)
        else:
            return redirect("announcement-list")
    return render(request, "core/announcement_form.html", {"form": form})
```

This assumes your existing CRUD workshop defines a URL named `announcement-list`. If it uses another name, update the redirect target. Add a URL pattern to your existing `core/urls.py`:

```python
from django.urls import path
from core.views import announcement_create_service

urlpatterns = [
    # Keep your existing URL patterns here.
    path("announcements/new-service/", announcement_create_service,
         name="announcement-create-service"),
]
```

**Do not replace your existing `urlpatterns`** with this snippet; add the new `path()` to the existing list.

Create `core/templates/core/announcement_form.html` (or adapt your current form template):

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Create announcement</title>
</head>
<body>
  <main>
    <h1>Create announcement</h1>
    <form method="post">
      {% csrf_token %}
      {{ form.non_field_errors }}
      {{ form.as_p }}
      <button type="submit">Create</button>
    </form>
  </main>
</body>
</html>
```

**Security note:** CSRF protection prevents certain cross-site request attacks; it does not replace user authentication, authorization, validation, or database constraints. If your application restricts creation to signed-in users, apply the appropriate access controls to this view.

**C1. Test manually:** Submit a valid announcement, then submit the same title in the same category with different capitalization. Confirm that the second submission shows a non-field error and does not create a duplicate. Also test an empty title and invalid category choice.

**Checkpoint C:** Capture one valid submission, one rejected submission with a visible error, and before/after database counts.

## 7. Guided Activity D — Automated Tests and Rollback Verification

Add `core/tests/test_services.py` (create `core/tests/__init__.py` if needed):

```python
from django.core.exceptions import ValidationError
from django.test import TestCase
from core.models import Announcement, Category
from core.services import create_announcement


class CreateAnnouncementServiceTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="WS09 Test Category")

    def test_valid_request_creates_normalized_announcement(self):
        item = create_announcement(
            category_id=self.category.pk,
            title="  Network Notice  ",
            message="  Scheduled maintenance  ",
        )
        self.assertEqual(item.title, "Network Notice")
        self.assertEqual(item.message, "Scheduled maintenance")
        self.assertEqual(Announcement.objects.count(), 1)

    def test_duplicate_title_is_rejected_without_extra_row(self):
        create_announcement(
            category_id=self.category.pk,
            title="Network Notice",
            message="First message",
        )
        before = Announcement.objects.count()
        with self.assertRaises(ValidationError):
            create_announcement(
                category_id=self.category.pk,
                title="network notice",
                message="Second message",
            )
        self.assertEqual(Announcement.objects.count(), before)

    def test_whitespace_only_title_does_not_write(self):
        with self.assertRaises(ValidationError):
            create_announcement(
                category_id=self.category.pk,
                title="   ",
                message="Message",
            )
        self.assertFalse(Announcement.objects.exists())

    def test_unknown_category_does_not_write(self):
        with self.assertRaises(ValidationError):
            create_announcement(
                category_id=999999,
                title="Valid title",
                message="Valid message",
            )
        self.assertFalse(Announcement.objects.exists())
```

Run:

```bash
docker compose exec web python manage.py test core.tests.test_services -v 2
```

**Note:** Django tests use a test database; ensure the PostgreSQL role has the required test-database privileges. The test database is separate from your working data. Do not attempt to repair a test failure by deleting your main database volume.

### D2. Deliberately introduce and diagnose a defect

Temporarily change the duplicate check to a case-sensitive exact match (`title=clean_title`) and rerun the tests. Observe which test fails and why. Restore `title__iexact=clean_title`, rerun the tests, and commit only the corrected implementation.

### D3. Verify an atomic multi-write workflow

WS08 introduced a workflow with multiple writes. Re-run its successful and failed transaction tests. A **failed** transaction must leave the relevant records unchanged. If your WS08 example uses different model names, use those existing tests rather than introducing a second artificial data model.

**Checkpoint D:** Record test names, expected results, actual results, the deliberately introduced defect, the fix, and the outcome of the WS08 rollback test.

## 8. Guided Activity E — Constraints and Concurrency

A service-level `exists()` check is useful for user feedback but is subject to a race condition: two concurrent requests might both observe that no duplicate exists and then both insert one. `transaction.atomic()` alone does not eliminate this race.

### E1. Consider a database constraint

For PostgreSQL-backed Django applications, a case-insensitive unique rule for title within a category can be expressed using a functional unique constraint. **This is an optional extension to the reference model and requires a deliberate migration**:

```python
# Illustration only: add inside Announcement.Meta if the rule fits your project.
from django.db import models
from django.db.models.functions import Lower

class Meta:
    constraints = [
        models.UniqueConstraint(
            "category", Lower("title"),
            name="unique_announcement_title_per_category_ci",
        ),
    ]
```

Before adding a constraint, check existing data for duplicates. A migration can fail if existing rows violate the new rule. Do not add the constraint to a project whose requirements permit duplicate titles.

### E2. Handle database errors at the correct boundary

When a database constraint rejects a write, Django may raise `IntegrityError`. Catch it **outside** the `atomic()` block that performed the failed write. Consider how the application will show a useful error without exposing raw database details. Do not add a blanket exception handler that hides unrelated defects.

### E3. Authorization review

For your semester application, identify which roles or users may create, modify, or delete the data involved in your chosen workflow. Record how the server enforces these rules. If your project does not yet implement authentication, document the gap rather than claiming that validation alone restricts access.

**Checkpoint E:** Explain the race condition, propose an appropriate database safeguard for one of your own rules, and distinguish data validation from authorization.

## 9. Independent Semester Project Challenge — Milestone 2 Preparation

Implement **one complete, meaningful business workflow** in your semester application. It must be more substantial than a simple single-field edit.

Examples (choose or adapt one relevant to your project):

- Event management: register a participant only when capacity remains and duplicate registration is prevented.
- Inventory: reserve stock only when the available quantity is sufficient.
- Help desk: assign a ticket only when the selected technician is active and the ticket is assignable.
- Booking: create a reservation only when the resource is available and the booking is valid.
- Content management: publish a record only when required fields and approval rules are satisfied.

### Required project implementation

1. Write a **business rule specification** with at least three acceptance criteria, including one rejection case.
2. Create or refactor a **service function** that coordinates the workflow.
3. Validate user input and enforce the business rule server-side.
4. Use the Django ORM for data retrieval and persistence.
5. If the workflow changes multiple records, use an appropriate transaction boundary; otherwise explain why a multi-write transaction is unnecessary and connect your project to the multi-write transaction demonstrated in WS08.
6. Provide a form/view or other application entry point that invokes the service and presents understandable errors.
7. Add automated tests for successful execution, invalid input, and rejected business rules; include a database state assertion after failure.
8. Demonstrate the workflow in the running application and document its relevance to Milestone 2.

### Minimum project evidence

| Evidence | Required content |
|---|---|
| Business rules | Three acceptance criteria, including a rejection case |
| Implementation | Service, integration point, ORM operation, validation |
| Test results | Test command, passing results, and failure-path database assertion |
| Application demonstration | Screenshots or concise screen recording showing success and rejection |
| Transaction evidence | WS08 rollback evidence and the project's transaction decision |
| GitHub | Commit hash, branch, and repository link |
| Reflection | What changed, what failed, how you verified correctness |

**Do not create a new Docker image or overwrite the Milestone 1 evidence unless a separate milestone instruction explicitly requires it.** This workshop prepares your active project for the upcoming Milestone 2 assessment.

## 10. Student Worksheet — Complete During the Workshop

Create `docs/worksheets/WS09-worksheet.md` in your repository, or use the instructor-provided worksheet format. Complete the following sections:

### Section 1 — Starting state

- Current Git branch and commit:
- Docker Compose services and migration status:
- Existing working CRUD feature:
- Milestone 1 evidence preserved (how verified):

### Section 2 — Business rule predictions

Record expected results for the five cases in Activity A. Explain one example of a rule that belongs in a service rather than a template.

### Section 3 — Reference service

- Which line normalizes input?
- Which lines enforce the duplicate rule?
- What does `full_clean()` do? Does `save()` invoke it automatically?
- What is the transaction boundary?
- Record the valid create and duplicate attempt results.

### Section 4 — Form and view

- Which form validation runs before the service?
- How is a service-level error displayed?
- Why is POST followed by a redirect on success?
- Show one valid and one invalid submission.

### Section 5 — Tests and debugging

| Test | Predicted result | Actual result | Evidence |
|---|---|---|---|
| Valid create | | | |
| Duplicate case-insensitive title | | | |
| Whitespace-only title | | | |
| Unknown category | | | |
| WS08 rollback scenario | | | |

Document the deliberate defect, observed failure, correction, and passing rerun.

### Section 6 — Concurrency and safeguards

- Explain the duplicate-check race condition.
- Describe a suitable database constraint or other concurrency strategy.
- Distinguish validation from authorization for your application.

### Section 7 — Semester project application

- Project name and workflow:
- Three acceptance criteria:
- Files created or modified:
- Service function and ORM calls:
- Transaction decision:
- Successful and rejected test results:
- Git commit hash and repository URL:

### Section 8 — Reflection

Respond in a short paragraph to each prompt:

1. Which rule is most important for protecting the integrity of your application's data, and why?
2. How did a failed test or invalid request change your understanding of reliable application behaviour?
3. What evidence will you carry forward into Milestone 2?

## 11. Checkpoints and Verification Checklist

- [ ] Existing Django/PostgreSQL environment starts without destroying persistent data.
- [ ] Reference service correctly handles valid and invalid input.
- [ ] Form/view displays service errors and redirects after successful POST.
- [ ] Automated tests pass, including rejection cases and unchanged row counts.
- [ ] Deliberate defect is documented and corrected.
- [ ] WS08 rollback behaviour is reverified.
- [ ] Concurrency limitation and a database safeguard are explained.
- [ ] One meaningful semester-project workflow is implemented and tested.
- [ ] Worksheet and reflection are complete.
- [ ] Code and evidence are committed and pushed; no secrets are committed.
- [ ] Milestone 1 tag and exported image remain unchanged.

## 12. Deliverables and Brightspace Submission

**In-class students:** Complete the workshop worksheet, participate in the class review, and commit/push code and evidence to GitHub. Follow the instructor's Brightspace submission instructions for any graded workshop activity.

**Absent students:** Complete the same exercises independently, submit the completed worksheet to Brightspace, and commit/push code and evidence to GitHub.

**All students:** Keep the workshop worksheet, automated tests, project code, screenshots, and reflection in a clearly named repository location. Provide the repository link and commit hash when requested. Do not submit secrets, passwords, `.env` contents, or private database credentials.

### Suggested commit messages

```bash
git status
git add core/services.py core/forms.py core/views.py core/urls.py core/tests docs/worksheets
# Stage any other intended project files explicitly after reviewing git status.
git commit -m "WS09 add validated application service and tests"
git push
```

If your project uses different paths, adapt the `git add` command. Inspect `git status` and `git diff --cached` before committing.

## 13. Milestone 2 Readiness Check

Your application should now have:

- CRUD operations from WS06;
- meaningful project-specific searching, filtering, or aggregation from WS07;
- verified multi-step transactional behaviour from WS08;
- a service-driven business workflow with validation and tests from WS09.

**WS09 is a workshop, not the Milestone 2 submission itself.** Milestone 2 will be assessed against its separately issued specification and rubric.

## 14. Knowledge Building — Quiz 09 Preview

Quiz 09 will use the established course format of **20 multiple-choice questions**, four answer choices, one correct answer, and reflective feedback. Prepare by explaining:

- input versus model versus business-rule validation;
- responsibilities of forms, views, services, models, and constraints;
- `full_clean()` and `ValidationError`;
- `transaction.atomic()` and correct exception boundaries;
- duplicate-check race conditions and database constraints;
- automated testing of accepted and rejected operations;
- evidence expected for Milestone 2.

## 15. Further Reading

- Django documentation — [Form and field validation](https://docs.djangoproject.com/en/stable/ref/forms/validation/)
- Django documentation — [Model instance validation](https://docs.djangoproject.com/en/stable/ref/models/instances/#validating-objects)
- Django documentation — [Database transactions](https://docs.djangoproject.com/en/stable/topics/db/transactions/)
- Django documentation — [Constraints reference](https://docs.djangoproject.com/en/stable/ref/models/constraints/)
- Django documentation — [Testing tools](https://docs.djangoproject.com/en/stable/topics/testing/tools/)

---

**End of Workshop 09 — Application Services, Validation & Business Rules**

# WS09 Worksheet - Application Services, Validation and Business Rules

## Section 1 - Starting state

- Current branch: `main`
- Starting commit: `ef79037`
- Repository: `Climbzzz/myapp`
- Existing working CRUD: announcement list, detail, create, update, and delete
- Existing transaction workflow: announcement move and allocation transfer
- Milestone 1 evidence: preserve the existing Milestone 1 tag and exported image; do not recreate or overwrite them
- Docker/Migration status: validation could not be executed in the host session because Docker and Django were unavailable

## Section 2 - Business rule predictions

| Request | Expected result |
|---|---|
| Valid category, new title, nonempty message | Create one announcement |
| Unknown category ID | Reject without creating a row |
| Title containing only spaces | Reject without creating a row |
| Duplicate title with different capitalization in one category | Reject |
| Same title in a different category | Allow |

The duplicate title rule belongs in a service, because it coordinates a
category lookup and compares existing records across a workflow. A template
cannot safely enforce or return server-side database state.

## Section 3 - Reference service

- Input normalization: `clean_title = title.strip()` and
  `clean_message = message.strip()` in `core/services.py`
- Duplicate rule: `Announcement.objects.filter(category=category,
  title__iexact=clean_title).exists()`
- `full_clean()` validates the model instance before persistence
- `save()` does not automatically call `full_clean()`
- The transaction boundary is `with transaction.atomic():`
- Valid requests normalize surrounding whitespace before creation
- Duplicate requests raise `ValidationError` and do not add a row

## Section 4 - Form and view

- `AnnouncementCreateForm` performs category existence, required-field,
  and length validation before calling the service
- The view catches `django.core.exceptions.ValidationError`, converts each
  message to a non-field form error, and renders the form again
- Invalid category choices are rejected by `ModelChoiceField`
- Successful POST uses a redirect to prevent duplicate submission on refresh
- The entry point is `/announcements/new-service/`

## Section 5 - Tests and debugging

| Test | Predicted result | Actual result | Evidence |
|---|---|---|---|
| Valid create | One normalized announcement | Implemented | `CreateAnnouncementServiceTests.test_valid_request_creates_normalized_announcement` |
| Duplicate case-insensitive title | Rejected, row count unchanged | Implemented | `test_duplicate_title_is_rejected_without_extra_row` |
| Whitespace-only title | Rejected, no row | Implemented | `test_whitespace_only_title_does_not_write` |
| Whitespace-only message | Rejected, no row | Implemented | `test_whitespace_only_message_does_not_write` |
| Unknown category | Rejected, no row | Implemented | `test_unknown_category_does_not_write` |
| Same title in another category | Allowed | Implemented | `test_same_title_is_allowed_in_a_different_category` |
| Duplicate view submission | Visible error, row count unchanged | Implemented | `test_service_view_displays_duplicate_error_and_does_not_write` |
| Valid view submission | Created and redirected | Implemented | `test_service_view_creates_announcement_and_redirects` |
| WS08 rollback scenarios | Relevant state unchanged | Existing tests retained | `AllocationTransferTests` and `AnnouncementMoveTransactionTests` |

Run:

```bash
docker compose exec web python manage.py test core.tests.CreateAnnouncementServiceTests -v 2
docker compose exec web python manage.py test core.tests.AllocationTransferTests core.tests.AnnouncementMoveTransactionTests -v 2
```

No deliberate defect was introduced or committed. The service deliberately
uses `title__iexact=clean_title`; a temporary change to exact `title=clean_title`
would fail the case-insensitive duplicate test and would then be restored.

## Section 6 - Concurrency and safeguards

The `exists()` check can race: two requests can check before either commit and
then both insert. `transaction.atomic()` does not remove that race. A
PostgreSQL functional unique constraint using `Lower("title")` scoped with
`category` is the appropriate database safeguard. Existing rows must be checked
for duplicates before migration, and `IntegrityError` must be handled outside
the failed atomic block.

Validation asks whether input and actions satisfy rules. Authorization asks
which user may perform an action. This project currently has no authentication
or role enforcement, so a server-side authorization gap is documented rather
than hidden.

## Section 7 - Semester project application

- Project: `myapp`
- Workflow: validate and create an announcement through the application service
- Acceptance criteria:
  1. A valid category, meaningful title, and meaningful message creates one
     announcement.
  2. Whitespace-only titles or messages and unknown categories are rejected.
  3. Duplicate titles are rejected case-insensitively within the selected
     category, while the same title may exist in another category.
- Files: `core/services.py`, `core/forms.py`, `core/views.py`, `core/urls.py`,
  `core/tests.py`, `templates/core/announcement_form.html`, `templates/base.html`
- ORM operations: category lookup and `Announcement` duplicate query/save
- Transaction decision: `transaction.atomic()` protects the service operation;
  a database uniqueness constraint remains necessary for concurrency safety
- Existing meaningful WS08 workflow: moving an announcement updates the
  category and creates `AnnouncementMove` audit history in one transaction
- Test evidence: focused class and existing rollback test classes are present;
  execution requires the project Docker/Django environment

## Section 8 - Reflection

Separating form validation, service rules, model validation, and persistence
made invalid requests testable and prevented duplicate or malformed records
through normal application entry points. The existing WS08 transaction tests
also show that multi-record workflows require rollback verification, not only
a successful execution path.

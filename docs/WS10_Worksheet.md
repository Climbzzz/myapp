# WS10 Worksheet - Testing, Debugging and Database Reliability

| Item | Student response/evidence |
|---|---|
| Repository and branch | `Climbzzz/myapp`, `main` |
| Starting commit SHA | `ef79037` (WS09 implementation grew the working tree) |
| Compose service names | `db`, `web` |
| Django version | `docker compose exec web python -m django --version` |
| Check/migration status | Run `docker compose exec web python manage.py check` and `migrate --check` |
| Test command and test database | `docker compose exec web python manage.py test core.tests -v 2`; Django creates a separate test database |
| Eight-test coverage matrix | See matrix below |
| Two unchanged-state assertions | Duplicate title service test and rejected allocation transfer test |
| Transaction rollback test result | Run [test_transactions.py](/home/climbzzz/myapp/core/tests/test_transactions.py) |
| Defect reproduction and fix | Non-string title `AttributeError` fixed with string-type guards |
| Database outage observation | Documented in [qa-runbook.md](/home/climbzzz/myapp/docs/qa-runbook.md) |
| Recovery and persistence evidence | Run G1-G4 locally with a development-only baseline row |
| QA runbook path | [docs/qa-runbook.md](/home/climbzzz/myapp/docs/qa-runbook.md) |
| Remaining risks | Case-insensitive duplicate race, authentication scope, and backup restore |
| Final commit SHA and GitHub URL | Add after the final commit and push |

## Coverage matrix

| Test name | Type | Expected result | Database state assertion | Result |
|---|---|---|---|---|
| `test_home_page_returns_success_and_database_query` | Smoke | Home responds with 200 | Query succeeds | Pending local Docker |
| `test_valid_create_post_creates_record_and_redirects` | CRUD integration | Record created and redirect returned | Count increases by one | Pending local Docker |
| `test_invalid_create_post_preserves_row_count` | Validation | Short title rejected | Count unchanged | Pending local Docker |
| `test_duplicate_title_is_rejected_without_extra_row` | Business rule | Duplicate rejected | Count unchanged | Pending local Docker |
| `test_category_name_is_unique_in_database` | Database constraint | Duplicate category rejected | One category remains | Pending local Docker |
| `test_successful_transfer_commits_all_changes` | Multi-record transaction | Balances and history updated | Exact balances and one transfer | Pending local Docker |
| `test_mid_operation_failure_rolls_back_both_updates` | Transaction rollback | Runtime failure raised | Balances unchanged | Pending local Docker |
| `test_category_counts_use_advanced_aggregation` | Advanced ORM | One category/one announcement | Exact aggregate | Pending local Docker |
| `test_anonymous_post_is_redirected_and_does_not_write` | Authorization | Anonymous POST denied | Count unchanged | Pending local Docker |
| `test_authenticated_valid_post_creates_and_redirects` | View integration | Authenticated POST succeeds | Count increases by one | Pending local Docker |
| `test_blank_title_rejected_by_model_validation` | Model validation | `ValidationError` raised | No write attempted | Pending local Docker |
| `test_zero_quantity_is_rejected_by_database_constraint` | Database constraint | `IntegrityError` raised | No transfer row | Pending local Docker |

## Reflection

1. A smoke test confirms essential HTTP/database connectivity; transactional
   correctness requires proving commit and rollback state.
2. A failed operation must preserve state so partial writes cannot corrupt the
   application or mislead later operations.
3. Model validation rejects blank title values, the service rejects duplicate
   titles and unknown categories, and database constraints protect persisted
   quantities and unique category names.
4. The deliberate non-string input defect showed that validation must guard
   normalized types before calling string methods.
5. A container restart demonstrates service recovery and named-volume persistence;
   it does not prove a backup restore.
6. Before deployment, add concurrency-safe uniqueness and a tested authentication
   and authorization policy across mutation views.

# WS10 QA Summary

## Defect reproduced and fixed

- Symptom: non-string announcement title or message input could raise
  `AttributeError` before the service's expected `ValidationError`.
- Root cause: `title.strip()` and `message.strip()` assumed strings.
- Fix: normalize only string values and convert invalid types to empty strings.
- Regression test:
  `core.tests.test_services.CreateAnnouncementServiceTests.test_non_string_title_does_not_raise_attribute_error`.

## Reliability improvements

- Added authentication to the service-backed create view.
- Added explicit unchanged-state assertions for duplicate, invalid, unauthorized,
  rejected transfer, and rejected move operations.
- Added focused model, service, transaction, and view test modules.
- Added logging for workflow category IDs without logging secrets or personal data.

## Residual risks

- The case-insensitive duplicate rule can still race between concurrent writes.
- There is no tested backup-and-restore procedure.
- Outage behavior is handled by Django/PostgreSQL defaults; user-facing retry
  behavior could be more explicit.
- The application has limited authentication UI; authorization coverage should
  expand to all mutation views before deployment.

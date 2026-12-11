# WS09 Application Services, Validation, and Business Rules

## Checkpoint A

### Why introduce a service layer instead of placing all logic in views?

A service layer helps separate business logic from the view code. This keeps views simpler and makes the application's rules easier to maintain and test.

---

## Checkpoint B

### What business rules were implemented in the service?

The service handles the creation of announcements and performs validation before saving data. This ensures the same rules are applied consistently regardless of where the service is called from.

---

## Checkpoint C

### How does centralizing business rules improve maintainability?

Having business rules in one location makes updates easier because changes only need to be made once. It also reduces the risk of the same rule being implemented differently throughout the application.

---

## Checkpoint D

### What happened when a valid announcement was created through the service?

The announcement was successfully saved to the database and appeared in the announcements list. The selected category was also assigned correctly.

---

## Checkpoint E

### What happened when a business rule was violated?

The service prevented the invalid data from being saved and returned an error message. This helped protect the integrity of the application data.

---

## Checkpoint F

### Why is service-level validation useful in addition to form validation?

Form validation protects against invalid user input, but service-level validation ensures that business rules are enforced no matter where the data comes from. This helps maintain consistent behavior throughout the application.

---

## Checkpoint G

### How do automated tests help verify business rules?

Automated tests check that business rules behave as expected under different conditions. They also help identify issues quickly when changes are made to the application.

---

# Reflection Questions

## What is the purpose of an application service?

An application service contains business logic that would otherwise be repeated in multiple places. It provides a central location for processing actions and enforcing rules.

---

## Why should business rules not be duplicated across several views?

Duplicating business rules increases the risk of inconsistent behavior and makes maintenance more difficult. Keeping rules in one location improves reliability and reduces code duplication.

---

## How does service-layer validation differ from model or form validation?

Form validation focuses on user input, while model validation focuses on data structure and integrity. Service-layer validation focuses on business-specific rules and application behavior.

---

## What evidence showed that the service layer was working correctly?

I successfully created announcements using the service-based workflow, and all automated tests passed successfully. The announcements were saved correctly and appeared in the application.

---

## How did testing improve confidence in your implementation?

Running the automated tests confirmed that the application's functionality and business rules behaved as expected. Passing tests helped verify that recent changes did not break existing features.

---

## What advantages does a service layer provide for future development?

A service layer makes the application easier to maintain, extend, and test. New features can be added without placing large amounts of logic inside views.

---

## What business rule would you add next?

I would add additional validation for announcement creation, such as preventing duplicate titles or restricting announcements that contain invalid content. This would help improve data quality and consistency.

---

# Summary

This workshop introduced the use of an application service layer to handle business logic separately from views. Announcements were successfully created through the service, validation rules were enforced consistently, and all automated tests passed. Using a service layer improved maintainability, testability, and overall application structure.
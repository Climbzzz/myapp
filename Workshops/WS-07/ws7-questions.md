# WS07 Worksheet Answers

## Checkpoint 0

### How many categories and announcements exist? Are any migrations unapplied?

My application contained existing categories and announcements from previous workshops along with the five WS07 sample records. The application loaded successfully at `/announcements/`, and there were no migration issues preventing the workshop activities.

---

## Checkpoint A

### Record the output of both seed runs and explain why repeatability matters.

The first execution created the WS07 sample records, while the second execution reported zero new records because `get_or_create()` prevented duplicates.

Repeatable seed data is important because it allows testing and deployment processes to be run multiple times without creating duplicate records or changing expected results.

---

## Checkpoint B

### Query 1

**Query**

```python
base.filter(title__icontains("event")).count()
```

**Predicted Result**

```text
1
```

**Actual Result**

```text
1
```

**Explanation**

Only the announcement "WS07 Community event" contains the word "event" in the title, so the prediction matched the actual result.

### Query 2

**Query**

```python
base.exclude(category__name="WS07 News").count()
```

**Predicted Result**

```text
3
```

**Actual Result**

```text
3
```

**Explanation**

There are five WS07 announcements in total. Excluding the two WS07 News announcements leaves three remaining announcements.

### Query 3

**Query**

```python
base.order_by("title")
```

**Predicted Result**

Announcements sorted alphabetically by title.

**Actual Result**

Announcements were displayed in alphabetical order.

**Explanation**

The prediction matched the result because `order_by("title")` sorts records alphabetically in ascending order.

---

## SQL Inspection

### Identify the SQL clauses corresponding to the relationship, filter, and ordering.

The relationship between Announcement and Category was represented by an `INNER JOIN` statement.

The filtering conditions were represented by the `WHERE` clause.

The alphabetical sorting was represented by the `ORDER BY` clause.

---

## Checkpoint C

### Write a query that returns WS07 News announcements or WS07 Events announcements whose titles contain registration.

**Expected Titles**

- WS07 Campus update
- WS07 Network notice
- WS07 Workshop registration

**Actual Titles**

- WS07 Campus update
- WS07 Network notice
- WS07 Workshop registration

**Explanation**

The query returned all announcements in the WS07 News category as well as the WS07 Events announcement containing the word "registration" in the title.

---

## Checkpoint D

### Produce a table of category names and announcement counts.

| Category | Count |
|-----------|--------|
| WS07 Events | 2 |
| WS07 News | 2 |
| WS07 Support | 1 |

### Which SQL concept is most closely related to `annotate(Count(...))`?

The SQL concept most closely related to `annotate(Count(...))` is `GROUP BY`, because records are grouped and counted by category.

---

## Checkpoint E

### Explain why the illustrative `F("capacity")` comparison is safer and more efficient.

The `F("capacity")` expression performs the comparison directly inside the database rather than loading every record into Python memory.

This improves performance, reduces memory usage, and allows PostgreSQL to optimize the comparison.

---

## Checkpoint F

### Record both measured query counts.

| Query Method | Query Count |
|-------------|------------|
| Without `select_related()` | 7 |
| With `select_related("category")` | 1 |

### Explain the difference between `select_related()` and `prefetch_related()`.

`select_related()` is used for ForeignKey and One-to-One relationships and retrieves related records using a SQL JOIN.

`prefetch_related()` is used for reverse and many-to-many relationships and performs separate queries that Django combines in Python.

---

## Checkpoint G

### Capture the filtered page, empty-results state, and pagination behavior. Record any defects and fixes.

The search functionality correctly returned matching announcements based on keywords.

The category filter successfully limited results to the selected category, and pagination preserved search and filter criteria between pages.

No significant defects were found during testing, and the search, filtering, and pagination features worked as expected.

---

## Checkpoint H

### Provide the test results and one debugging observation.

All automated tests completed successfully and verified the query functionality.

During debugging, inspecting generated SQL helped confirm that search and category filters were being applied correctly by the Django ORM.

---

# Reflection Questions

## What is the difference between retrieving all records and answering a business question through a query?

Retrieving all records returns raw data, while a business query filters, organizes, or summarizes data to answer a specific question.

Business-focused queries provide useful information rather than large amounts of unrelated data.

---

## Which query operation was most useful for your semester application, and why?

Search and filtering were the most useful operations because they allow users to quickly locate relevant records without reviewing every entry.

These features improve both efficiency and usability.

---

## How do `aggregate()` and `annotate()` differ?

`aggregate()` returns summary values for an entire QuerySet.

`annotate()` adds calculated values to each object returned by the QuerySet.

---

## What is an N+1 query problem, and how did you investigate it?

An N+1 query problem occurs when one query retrieves records and additional queries are executed to retrieve related data.

I investigated it by comparing query counts with and without `select_related()`.

---

## How does Django ORM help prevent SQL injection when handling user-controlled search values?

Django ORM uses parameterized queries and safely handles user input instead of concatenating values directly into SQL statements.

This reduces the risk of SQL injection attacks.

---

## What test or debugging observation changed your understanding of your application?

Inspecting generated SQL showed how Django translates ORM queries into SQL joins, filtering conditions, and ordering operations.

This improved my understanding of how database queries are executed behind the scenes.

---

## What query capability should be improved before the next milestone?

Additional filtering options and more advanced search capabilities would improve the application's usability and help users find information more efficiently.

---

# Independent Challenge

## Business Question

How can users quickly find announcements relevant to a specific category or keyword?

## Why It Matters

Users need an efficient way to locate information without manually reviewing every announcement.

## Models and Relationships Used

The solution uses the `Announcement` and `Category` models connected through a ForeignKey relationship.

## Operations Implemented

### Discovery Operation

Search and category filtering were implemented to allow users to find announcements matching specific keywords or categories.

### Efficiency Operation

`select_related("category")` was implemented to reduce database queries and improve performance when displaying announcement lists with categories.

## SQL Concept

The solution uses filtering (`WHERE`), joins (`INNER JOIN`), and ordering (`ORDER BY`) generated automatically by the Django ORM.

## Performance Consideration

Using `select_related("category")` reduced the query count from 7 queries to 1 query, improving database efficiency and reducing unnecessary database access.

## Data Integrity Consideration

The application uses Django ORM parameterized queries, which help prevent SQL injection and ensure user input is handled safely.
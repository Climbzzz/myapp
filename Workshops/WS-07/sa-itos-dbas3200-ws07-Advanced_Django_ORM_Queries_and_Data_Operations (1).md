# DBAS 3200 — Data-Driven Application Programming

# Workshop 07 — Advanced Django ORM Queries & Data Operations

**Fall 2026 | Self-Guided Tutorial & Applied Workshop**

## Workshop Details

| Field | Details |
|---|---|
| Course | DBAS 3200 — Data-Driven Application Programming |
| Workshop | WS07 — Advanced Django ORM Queries & Data Operations |
| Instructor | Davis Boudreau |
| Suggested duration | 6–8 hours, including independent application and verification |
| Environment | VS Code; Python; Django; PostgreSQL; Docker Compose; Git/GitHub |
| Starting point | The `myapp` project developed through WS03–WS06 |
| Learning mode | Self-guided tutorial, guided practice, independent challenge, verification and reflection |
| Assessment | Formative / project preparation; any graded status is determined by the course workplan |
| Submission | Commit and push technical evidence to GitHub; follow the worksheet policy below |

> **Project context:** The `Announcement` and `Category` models provide a common learning environment. Your semester application is the long-term product. You will transfer the query techniques from this workshop to the database designed for Milestone 1 and the CRUD functionality developed in subsequent project work.

## 1. Where Workshop 07 Fits

```mermaid
flowchart LR
    subgraph FOUNDATION["FOUNDATION — WS03–WS05"]
        direction TB
        A["Docker + PostgreSQL"]
        B["Models + Relationships"]
        A --> B
    end
    subgraph CRUD["APPLICATION — WS06"]
        direction TB
        C["Forms + Validation"]
        D["CRUD Views + Templates"]
        C --> D
    end
    subgraph QUERY["DATA INTELLIGENCE — WS07"]
        direction TB
        E["Filter + Sort + Search"]
        F["Aggregate + Group"]
        G["Optimize + Test"]
        E --> F --> G
    end
    subgraph PROJECT["SEMESTER PROJECT"]
        direction TB
        H["Project-Specific Queries"]
        I["Evidence + Improvements"]
        H --> I
    end
    B --> C
    D --> E
    G --> H
```

**Guiding question:** *How can an application transform relational data into useful, correct, and efficient information for its users?*

### Learning outcomes

By the end of WS07, you should be able to:

1. Construct ORM queries using filters, lookups, sorting, slicing, and relationship traversal.
2. Implement user-controlled searching and filtering without unsafe SQL string construction.
3. Use `aggregate()`, `annotate()`, `Count`, and related expressions to answer business questions.
4. Apply `Q` and `F` expressions to express compound conditions and database-side comparisons.
5. Explain lazy evaluation, inspect generated SQL, and identify avoidable N+1 queries.
6. Write automated tests that verify query correctness, boundary conditions, and user-visible results.
7. Apply at least two meaningful query operations to your semester application and document the business value.

**Course alignment:** Data access layer/ORM implementation, database interaction, manipulation and retrieval of data, and professional documentation. Transactional control is introduced conceptually here and explored more fully in a later workshop.

## 2. Prerequisites and Starting-State Check

You should already have:

- A working Docker Compose environment with `web` (Django) and `db` (PostgreSQL) services.
- Django models `Category` and `Announcement`, with a foreign-key relationship.
- Applied migrations and existing sample records.
- CRUD views, URLs, and templates from WS06.
- A Git repository with no secrets committed.

**Do not run `docker compose down -v`.** This removes named database volumes and can destroy your workshop data.

From the project directory:

```bash
docker compose up -d --build
docker compose ps
docker compose exec web python manage.py check
docker compose exec web python manage.py showmigrations core
```

If migrations are pending, investigate before proceeding. Use `docker compose exec web python manage.py migrate` only when the migrations are understood and appropriate.

### Reference models

The workshop assumes the following WS05/WS06 model structure. **Do not replace working project models just to match this example.** Adapt queries to your actual field names.

```python
# core/models.py — reference only
from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=80, unique=True)

    def __str__(self):
        return self.name

class Announcement(models.Model):
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="announcements",
    )
    title = models.CharField(max_length=120)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
```

**Checkpoint 0 — Record your starting state:** How many categories and announcements exist? Can you open `/announcements/`? Are any migrations unapplied? Record the answers in your worksheet.

## 3. Concepts: From CRUD to Business Questions

CRUD answers *can we create, retrieve, update, and delete records?* Advanced queries answer *which records matter, how are they related, what patterns exist, and how can we retrieve them efficiently?*

| Business question | Django ORM technique | SQL concept |
|---|---|---|
| Which announcements belong to News? | `filter(category__name="News")` | `WHERE` and `JOIN` |
| Which are the newest five? | `order_by("-created_at")[:5]` | `ORDER BY` and `LIMIT` |
| Which titles contain “update”? | `title__icontains="update"` | Case-insensitive pattern matching |
| How many announcements exist? | `count()` | `COUNT(*)` |
| How many per category? | `annotate(total=Count("announcements"))` | `GROUP BY` |
| Which match either condition? | `Q(...) \| Q(...)` | `OR` |
| How can related categories load efficiently? | `select_related("category")` | Join-based related-object loading |

### QuerySets and lazy evaluation

A Django `QuerySet` describes a database query. Constructing or refining one generally does **not** immediately execute SQL. Iterating, converting to a list, or requesting certain results triggers evaluation. Methods such as `count()` and `exists()` execute specialized queries unless the relevant result cache is already populated.

**Predict:** Does this execute SQL immediately?

```python
qs = Announcement.objects.filter(title__icontains="update")
```

**Answer after testing:** Creating the `QuerySet` alone does not normally fetch its records. `list(qs)` will execute it.

### Safe data access

ORM lookups accept values as parameters; they do not require you to assemble SQL statements using string concatenation. For user-controlled filters, validate allowed fields and choices before constructing queries. Avoid `raw()` or hand-built SQL unless necessary and always parameterize SQL values.

## 4. Guided Activity A — Build a Reliable Query Dataset

**What:** Create recognizable categories and announcements for predictable query results.

**Why:** Query demonstrations are difficult to verify when records and expected outcomes are unknown.

**How:** Use a repeatable fixture script. This adds workshop-specific records without deleting existing data. The use of `get_or_create` helps avoid duplicates when you rerun it.

Create `core/management/commands/seed_ws07.py`. Ensure the parent directories contain `__init__.py` files:

```text
core/
  management/
    __init__.py
    commands/
      __init__.py
      seed_ws07.py
```

```python
# core/management/commands/seed_ws07.py
from django.core.management.base import BaseCommand
from core.models import Announcement, Category


class Command(BaseCommand):
    help = "Create repeatable WS07 example data"

    def handle(self, *args, **options):
        examples = [
            ("WS07 News", "WS07 Campus update", "A campus services update."),
            ("WS07 News", "WS07 Network notice", "Scheduled network maintenance."),
            ("WS07 Events", "WS07 Workshop registration", "Registration is now open."),
            ("WS07 Events", "WS07 Community event", "An event for the community."),
            ("WS07 Support", "WS07 Password guidance", "Review account security."),
        ]
        created_count = 0
        for category_name, title, message in examples:
            category, _ = Category.objects.get_or_create(name=category_name)
            _, created = Announcement.objects.get_or_create(
                category=category,
                title=title,
                defaults={"message": message},
            )
            created_count += int(created)
        self.stdout.write(self.style.SUCCESS(
            f"WS07 seed complete: {created_count} new announcements"
        ))
```

Run:

```bash
docker compose exec web python manage.py seed_ws07
docker compose exec web python manage.py seed_ws07
```

The second run should report **0 new announcements**, assuming the same category/title combinations remain. Your database may contain other records from earlier workshops; use the `WS07` prefix to distinguish the reference dataset.

**Checkpoint A:** Record the output of both seed runs and explain why repeatability matters in testing and deployment.

## 5. Guided Activity B — Filtering, Lookups, Sorting and Slicing

Open the Django shell:

```bash
docker compose exec web python manage.py shell
```

Enter:

```python
from core.models import Announcement, Category

# Start with only the workshop dataset.
base = Announcement.objects.filter(title__startswith="WS07")

# Exact match through a relationship.
news = base.filter(category__name="WS07 News")
print(list(news.values_list("title", flat=True)))

# Case-insensitive partial match.
updates = base.filter(title__icontains="update")
print(list(updates.values_list("title", flat=True)))

# Newest records first; stable tie-breaker by primary key.
newest = base.order_by("-created_at", "-pk")[:3]
print(list(newest.values_list("title", flat=True)))

# Does any matching record exist?
print(base.filter(category__name="WS07 Support").exists())

# How many matching records?
print(base.count())
```

**What to notice:** `filter()` returns a `QuerySet`, `exists()` returns a boolean, and `count()` returns a number. Slicing a QuerySet applies a database limit when used in this way. Use explicit ordering whenever a consistent order matters.

### Predict → Run → Explain

Before executing each query, predict its result:

```python
base.filter(title__icontains="event").count()
base.exclude(category__name="WS07 News").count()
base.order_by("title").values_list("title", flat=True)
```

**Checkpoint B:** Supply three query statements, their predicted results, their actual results, and a short explanation of any differences.

### Compare one ORM query with SQL

```python
query = Announcement.objects.filter(
    category__name="WS07 News",
    title__startswith="WS07",
).order_by("title")
print(query.query)
```

The generated SQL should include a join between announcements and categories, filtering, and ordering. **The exact SQL text and quoting depend on Django and the database backend.** Do not paste SQL values into application code to replace the ORM.

**Checkpoint:** Identify the SQL clauses corresponding to the relationship, filter, and ordering.

## 6. Guided Activity C — Compound Conditions with `Q`

**What:** Express AND/OR/NOT conditions beyond simple keyword arguments.

**Why:** Real users ask questions such as “show news notices or support announcements containing a keyword.”

```python
from django.db.models import Q

base = Announcement.objects.filter(title__startswith="WS07")

matching = base.filter(
    Q(category__name="WS07 News") |
    Q(title__icontains="password")
).order_by("title")

print(list(matching.values_list("title", flat=True)))
```

For an AND condition:

```python
matching = base.filter(
    Q(category__name="WS07 Events") &
    Q(title__icontains="event")
)
```

**Experiment:** Use `~Q(category__name="WS07 Events")` to exclude event announcements. Explain the difference between `|`, `&`, and `~` in your worksheet.

**Checkpoint C:** Write a query that returns WS07 News announcements **or** WS07 Events announcements whose titles contain `registration`. Show the expected titles and the actual titles.

## 7. Guided Activity D — Counting, Grouping and Aggregation

**What:** Turn individual records into summary information.

**Why:** Dashboards and reports commonly require counts and totals rather than full record lists.

```python
from django.db.models import Count

# Overall count for the WS07 dataset.
print(Announcement.objects.filter(title__startswith="WS07").count())

# Counts by category, including categories with no matching WS07 records.
summary = Category.objects.filter(name__startswith="WS07").annotate(
    ws07_total=Count(
        "announcements",
        filter=Q(announcements__title__startswith="WS07"),
    )
).order_by("name")

for category in summary:
    print(category.name, category.ws07_total)
```

Because the aggregate uses a **filtered count**, unrelated announcements in a category do not inflate the WS07 totals. For the initial seeded dataset, the expected counts are News = 2, Events = 2, Support = 1 (sorted by name in the actual output).

### Aggregate a single result

```python
result = Announcement.objects.filter(
    title__startswith="WS07"
).aggregate(total=Count("id"))
print(result)  # {'total': 5} for the untouched seeded dataset
```

**Important distinction:** `aggregate()` returns a dictionary of summary values; `annotate()` attaches calculated values to each row/object in a QuerySet.

**Checkpoint D:** Produce a table of category names and announcement counts. Identify which SQL concept is most closely related to `annotate(Count(...))`.

## 8. Guided Activity E — Database-Side Comparisons with `F`

**What:** Compare fields or compute values at the database level.

**Why:** `F` expressions allow database-side operations without first loading each value into Python.

For our existing model, demonstrate a field-length comparison using database functions:

```python
from django.db.models.functions import Length

long_titles = Announcement.objects.filter(
    title__startswith="WS07"
).annotate(title_length=Length("title")).filter(
    title_length__gte=20
)

for item in long_titles:
    print(item.title, item.title_length)
```

An `F` expression is most useful when comparing two model fields or updating a numeric field. For example, **in a future project model** containing `capacity` and `registered_count`:

```python
# Illustration only — do not execute unless your model has these fields.
from django.db.models import F

available = Event.objects.filter(registered_count__lt=F("capacity"))
```

**Checkpoint E:** Explain why the illustrative `F("capacity")` comparison is safer and more efficient than loading every event into Python and comparing the values there. Do not add unnecessary fields to `Announcement` just to run this example.

## 9. Guided Activity F — Efficient Related-Object Queries

### The N+1 problem

**What:** Identify repeated queries caused by accessing related objects one at a time.

**Why:** An application may appear fast with five records but become slow with hundreds or thousands.

In the Django shell:

```python
from django.db import connection
from django.test.utils import CaptureQueriesContext
from core.models import Announcement

base = Announcement.objects.filter(title__startswith="WS07").order_by("pk")

with CaptureQueriesContext(connection) as queries:
    rows = list(base)
    labels = [(row.title, row.category.name) for row in rows]
print("Without select_related:", len(queries))

with CaptureQueriesContext(connection) as queries:
    rows = list(base.select_related("category"))
    labels = [(row.title, row.category.name) for row in rows]
print("With select_related:", len(queries))
```

This experiment creates **fresh QuerySets for each measured block**. For the five seeded records, the first block typically performs one query for announcements and additional queries for categories; the second typically performs one joined query. Exact counts can vary with query caching and application configuration.

### Choose the right technique

- `select_related("category")`: foreign-key or one-to-one relationships; joins related rows into the main query.
- `prefetch_related("announcements")`: reverse or many-to-many relationships; performs separate queries and combines the results in Python.

```python
categories = Category.objects.filter(
    name__startswith="WS07"
).prefetch_related("announcements")

for category in categories:
    print(category.name, [a.title for a in category.announcements.all()])
```

**Checkpoint F:** Record both measured query counts. Explain the difference between `select_related()` and `prefetch_related()` and when you would use each in your own project.

## 10. Guided Activity G — Add Search, Filter and Pagination to the Application

**What:** Make query features available through the browser rather than only through the Django shell.

**Why:** Application users need usable ways to explore records.

Modify the WS06 `AnnouncementListView` rather than replacing unrelated project code:

```python
# core/views.py — update the existing list view
from django.db.models import Q
from django.views.generic import ListView
from core.models import Announcement, Category


class AnnouncementListView(ListView):
    model = Announcement
    template_name = "announcements/list.html"
    context_object_name = "announcements"
    paginate_by = 5

    def get_queryset(self):
        queryset = Announcement.objects.select_related("category")
        search = self.request.GET.get("q", "").strip()[:100]
        category_id = self.request.GET.get("category", "").strip()

        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) |
                Q(message__icontains=search)
            )
        if category_id.isdecimal():
            queryset = queryset.filter(category_id=int(category_id))
        elif category_id:
            # An invalid category parameter should not silently broaden results.
            queryset = queryset.none()

        return queryset.order_by("-created_at", "-pk")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["categories"] = Category.objects.order_by("name")
        context["current_search"] = self.request.GET.get("q", "").strip()[:100]
        context["current_category"] = self.request.GET.get("category", "").strip()
        return context
```

`ListView` handles pagination automatically through `paginate_by`. The category parameter is constrained to digits and filtered as an integer; Django will safely parameterize the database query. In a production system, also consider explicit length/range validation and a form class for more complex filters.

Add a search/filter form near the top of `templates/announcements/list.html` (retain your WS06 listing markup):

```html
<form method="get">
  <label for="search">Search announcements</label>
  <input id="search" name="q" value="{{ current_search }}">

  <label for="category">Category</label>
  <select id="category" name="category">
    <option value="">All categories</option>
    {% for category in categories %}
      <option value="{{ category.pk }}"
        {% if current_category == category.pk|stringformat:"s" %}selected{% endif %}>
        {{ category.name }}
      </option>
    {% endfor %}
  </select>
  <button type="submit">Apply filters</button>
</form>
```

At the end of the listing, add pagination links that retain the current search and category filter:

```html
{% if is_paginated %}
<nav aria-label="Announcement pages">
  {% if page_obj.has_previous %}
    <a href="?q={{ current_search|urlencode }}&amp;category={{ current_category|urlencode }}&amp;page={{ page_obj.previous_page_number }}">Previous</a>
  {% endif %}
  <span>Page {{ page_obj.number }} of {{ paginator.num_pages }}</span>
  {% if page_obj.has_next %}
    <a href="?q={{ current_search|urlencode }}&amp;category={{ current_category|urlencode }}&amp;page={{ page_obj.next_page_number }}">Next</a>
  {% endif %}
</nav>
{% endif %}
```

**Manual test cases:**

1. Search for `WS07` and verify the five seeded records appear across pages.
2. Filter to `WS07 News` and verify only the matching category appears.
3. Combine `WS07` search and a category selection.
4. Enter a search that returns zero records; the page should not crash.
5. Request an invalid category such as `?category=abc`; verify no results and no server error.
6. Navigate to page 2 and verify the search and category values persist.

**Checkpoint G:** Capture the filtered page, the empty-results state, and the pagination behavior. Record any defects and the changes you made to fix them.

## 11. Testing and Debugging

### Automated tests

Create `core/tests/test_ws07_queries.py` and ensure `core/tests/__init__.py` exists. If you already have a `core/tests.py` file, **do not create a `core/tests/` package alongside it**; instead add these tests to the existing module or reorganize your tests carefully.

```python
# core/tests/test_ws07_queries.py
from django.test import TestCase
from django.urls import reverse
from django.db.models import Count
from core.models import Announcement, Category


class AdvancedQueryTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.news = Category.objects.create(name="News")
        cls.events = Category.objects.create(name="Events")
        Announcement.objects.create(
            category=cls.news, title="Campus update",
            message="Campus systems will be updated soon.",
        )
        Announcement.objects.create(
            category=cls.news, title="Network notice",
            message="Network maintenance is planned.",
        )
        Announcement.objects.create(
            category=cls.events, title="Workshop registration",
            message="Registration for the workshop is open.",
        )

    def test_category_filter(self):
        self.assertEqual(
            Announcement.objects.filter(category__name="News").count(), 2
        )

    def test_case_insensitive_search(self):
        self.assertEqual(
            Announcement.objects.filter(title__icontains="UPDATE").count(), 1
        )

    def test_grouped_counts(self):
        totals = dict(
            Category.objects.annotate(total=Count("announcements"))
            .values_list("name", "total")
        )
        self.assertEqual(totals, {"News": 2, "Events": 1})

    def test_list_search(self):
        # Assumes the WS06 URL is named 'announcement_list'.
        response = self.client.get(reverse("announcement_list"), {"q": "update"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Campus update")
        self.assertNotContains(response, "Network notice")

    def test_invalid_category_returns_no_results(self):
        response = self.client.get(reverse("announcement_list"), {"category": "abc"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["announcements"]), 0)
```

**Adaptation note:** If your WS06 URL uses a namespace, replace `reverse("announcement_list")` with the correct namespaced route. If the URL name differs, use the name in your own `core/urls.py`.

Run:

```bash
docker compose exec web python manage.py test core
```

The Django test runner normally creates a separate test database. It does not require deleting your development database volume. If test database creation fails, investigate PostgreSQL permissions and service configuration.

### VS Code Run & Debug

1. Open the Django project in VS Code.
2. Set a breakpoint in `AnnouncementListView.get_queryset()`.
3. Run the Django application using your established Docker/VS Code debugging setup; if remote debugging is not configured, use `breakpoint()` only in a controlled interactive development process, or inspect values with the Django shell and logs.
4. Request `/announcements/?q=WS07`.
5. Inspect `search`, `category_id`, and the constructed `queryset`.
6. Compare the SQL generated by `print(queryset.query)` with your expected filters.
7. Change the query and repeat; document one debugging observation.

**Checkpoint H:** Provide the test results and a short explanation of one issue you identified or ruled out while debugging.

## 12. Independent Challenge — Your Semester Application

**Scenario:** A stakeholder using your semester application needs to locate records, understand activity, and make a decision based on related data. The basic CRUD interface alone is not sufficient.

**Your task:** Choose a realistic business question relevant to your own project. Implement and verify **at least two distinct advanced data operations** from the following groups:

- **Discovery:** Search, filtering, combined `Q` conditions, ordering, or pagination.
- **Insight:** Aggregation, grouping, `Count`, filtered annotation, or a calculated field.
- **Efficiency:** `select_related`, `prefetch_related`, or a documented query-count improvement.

At least one operation must use a relationship between two models. Your two operations must come from **different groups**. Implement them in your project's ORM layer, view, service, management command, or tested prototype, as appropriate to your project's current stage.

### Example business questions (choose your own)

| Application | Possible query | Business value |
|---|---|---|
| Event management | Events with available capacity | Supports registration decisions |
| Inventory | Products below a reorder threshold | Supports purchasing |
| Help desk | Open tickets by priority and team | Supports workload management |
| Healthcare scheduling | Appointments by practitioner and date | Supports scheduling |
| Equipment tracking | Overdue maintenance by equipment type | Supports operational planning |

**Required independent-challenge evidence:**

1. State the business question and explain why it matters.
2. Identify the models and relationships used.
3. Show the ORM code and the actual results.
4. Include a corresponding SQL concept or inspected generated SQL.
5. Write at least one automated test per operation.
6. Explain any performance or data-integrity considerations.
7. Commit and push the work to GitHub; include the commit reference in your worksheet.

**Important:** Do not modify your Milestone 1 tagged submission or exported image retroactively. Continue project development in the active branch and package a new image only when the next project deliverable requires it.

## 13. Verification Checklist

Complete this checklist before concluding the workshop:

- [ ] Docker Compose services are healthy and Django system checks pass.
- [ ] WS07 reference data was created without destroying existing data.
- [ ] Filters, relationship lookups, sorting, and slicing were demonstrated.
- [ ] At least one `Q` expression was tested.
- [ ] A category-level count was generated using `annotate()`.
- [ ] Generated SQL was inspected and explained.
- [ ] Related-object query efficiency was investigated.
- [ ] Search, category filtering, and pagination work in the browser.
- [ ] Automated tests pass or failures are documented and corrected.
- [ ] Two advanced operations were applied to the semester project.
- [ ] Evidence is committed and pushed to GitHub without secrets.
- [ ] The workshop worksheet is complete.

## 14. Troubleshooting Reference

| Symptom | Likely cause | Investigation or correction |
|---|---|---|
| `no such table` or missing relation | Migrations not applied to active database | Check `showmigrations`, database settings, and `migrate` |
| Seed command not found | Missing `management/commands` package or `__init__.py` | Verify folder structure and restart command |
| Query returns zero records | Incorrect field, category, or search term | Inspect seed output and run the filter incrementally |
| `FieldError` | Invalid ORM lookup or field name | Inspect `core/models.py` and query path |
| `NoReverseMatch` | URL name differs from example | Check `core/urls.py` and namespaces |
| Pagination drops search | Query string omitted from page links | Preserve `q` and `category` in pagination links |
| Repeated SQL queries | Related objects accessed without eager loading | Compare with `select_related` / `prefetch_related` |
| Test discovery fails | `tests.py` and `tests/` naming conflict | Use one consistent test layout |
| Unexpected aggregate totals | Other records included or join multiplication | Restrict the dataset; use filtered `Count` or `distinct=True` where appropriate |
| Connection error | Database service not healthy or wrong hostname | Check `docker compose ps`, logs, and `db` host setting |

## 15. Reflection and Professional Practice

Answer in complete sentences:

1. What is the difference between retrieving all records and answering a business question through a query?
2. Which query operation was most useful for your semester application, and why?
3. How do `aggregate()` and `annotate()` differ?
4. What is an N+1 query problem, and how did you investigate it?
5. How does Django ORM help prevent SQL injection when handling user-controlled search values?
6. What test or debugging observation changed your understanding of your application?
7. What query capability should be improved before the next milestone?

### Git workflow

```bash
git status
git add core templates README.md
git commit -m "WS07 add advanced ORM queries, search, and tests"
git push
```

Adapt the paths to your repository and review staged files before committing. Never commit `.env`, database dumps containing sensitive data, or credentials.

## 16. Worksheet and Submission Protocol

**All students complete the WS07 worksheet.**

- **In class:** Complete the worksheet during the workshop and participate in the end-of-class review. Do **not** submit the worksheet unless instructed.
- **Absent:** Complete the entire workshop and worksheet independently and submit the worksheet to Brightspace.
- **Everyone:** Commit and push the technical evidence, including tests and project-specific query work, to GitHub.

This workshop is formative project preparation unless a separate course assessment explicitly assigns a grade. It is **not** an additional semester project milestone or a request to upload a new Docker image to Brightspace.

### Suggested worksheet response structure

| Section | Evidence to record |
|---|---|
| Starting state | Service status, migrations, counts |
| Predictions | Three predicted query results and actual results |
| Filtering | ORM code and generated SQL observation |
| Compound conditions | `Q` expression and verified records |
| Aggregation | Category summary and interpretation |
| Efficiency | Query counts before/after eager loading |
| Browser functionality | Search/filter/pagination screenshots or test evidence |
| Automated tests | Test command, results, fixes |
| Semester project | Business question, two operations, models, tests |
| Reflection | Answers to seven questions |
| Git evidence | Repository URL, branch, commit hash |

## 17. Evaluation Guide — A / P / T / F / R

| Dimension | What successful work demonstrates |
|---|---|
| **A — Accuracy** | Correct query logic, counts, filters, and verified results |
| **P — Process** | Predict → implement → run → inspect → debug → improve |
| **T — Technical execution** | Working Django/PostgreSQL queries, browser features, and tests |
| **F — Functional application** | Queries answer meaningful stakeholder questions in the semester project |
| **R — Reflection and reporting** | Clear explanations, documented evidence, professional Git practices |

**Instructor verification:** Inspect the repository and test output; ask the student to explain one query, its business purpose, and its generated SQL. Verify that project-specific operations use real model relationships and that test assertions match intended behavior.

## 18. Exit Evidence — Demonstrate, Explain, Improve

Before leaving, be prepared to show:

1. A filtered and paginated announcements page.
2. A category count produced with Django ORM.
3. An example of a relationship-aware query and the SQL it generates.
4. Evidence that a query optimization or query-count investigation was performed.
5. Two tested advanced operations relevant to your semester project.
6. A Git commit containing the workshop's technical evidence.

**Looking ahead — Workshop 08:** Transactions and Data Integrity. You will explore multi-step database operations, atomicity, rollback, and strategies for protecting data consistency.

---

*DBAS 3200 — WS07 | Instructor: Davis Boudreau | Fall 2026*

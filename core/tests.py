# Create your tests here.
from django.test import TestCase
from django.urls import reverse
from django.db import connection, IntegrityError, transaction
from django.core.exceptions import ValidationError
from django.db.models import Count, F, Q
from django.db.models.functions import Length
from django.core.management import call_command
from django.test.utils import CaptureQueriesContext
from io import StringIO

from .models import (
    AllocationPool,
    AllocationTransfer,
    Announcement,
    AnnouncementMove,
    Category,
)
from .services import (
    AnnouncementMoveError,
    TransferError,
    create_announcement,
    move_announcement,
    transfer_allocation,
)


class AnnouncementCrudTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(name="Workshop Tests")
        cls.announcement = Announcement.objects.create(
            category=cls.category,
            title="Original announcement",
            message="Original announcement message",
        )

    def test_list_displays_announcement(self):
        response = self.client.get(reverse("announcement-list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Original announcement")

    def test_create_valid_announcement(self):
        response = self.client.post(
            reverse("announcement-create"),
            {
                "category": self.category.pk,
                "title": "New announcement",
                "message": "A valid new message for testing",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            Announcement.objects.filter(title="New announcement").exists()
        )

    def test_create_rejects_short_title(self):
        response = self.client.post(
            reverse("announcement-create"),
            {
                "category": self.category.pk,
                "title": "Hi",
                "message": "A valid message for testing",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "at least 5 characters")
        self.assertFalse(Announcement.objects.filter(title="Hi").exists())

    def test_update_announcement(self):
        response = self.client.post(
            reverse("announcement-update", args=[self.announcement.pk]),
            {
                "category": self.category.pk,
                "title": "Updated announcement",
                "message": "Updated announcement message",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.announcement.refresh_from_db()
        self.assertEqual(self.announcement.title, "Updated announcement")

    def test_get_delete_page_does_not_delete(self):
        response = self.client.get(
            reverse("announcement-delete", args=[self.announcement.pk])
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            Announcement.objects.filter(pk=self.announcement.pk).exists()
        )

    def test_post_delete_removes_announcement(self):
        response = self.client.post(
            reverse("announcement-delete", args=[self.announcement.pk])
        )
        self.assertEqual(response.status_code, 302)
        self.assertFalse(
            Announcement.objects.filter(pk=self.announcement.pk).exists()
        )

    def test_detail_displays_announcement(self):
        response = self.client.get(
            reverse("announcement-detail", args=[self.announcement.pk])
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Original announcement")
        self.assertContains(response, "Workshop Tests")

    def test_update_rejects_short_message(self):
        response = self.client.post(
            reverse("announcement-update", args=[self.announcement.pk]),
            {
                "category": self.category.pk,
                "title": "Valid updated title",
                "message": "x",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "at least 10 characters")
        self.announcement.refresh_from_db()
        self.assertEqual(
            self.announcement.message,
            "Original announcement message",
        )

    def test_create_rejects_whitespace_message(self):
        response = self.client.post(
            reverse("announcement-create"),
            {
                "category": self.category.pk,
                "title": "Valid title",
                "message": "   ",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "This field is required.")

    def test_missing_detail_returns_404(self):
        response = self.client.get(
            reverse("announcement-detail", args=[999999])
        )
        self.assertEqual(response.status_code, 404)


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

    def test_whitespace_only_message_does_not_write(self):
        with self.assertRaises(ValidationError):
            create_announcement(
                category_id=self.category.pk,
                title="Valid title",
                message="   ",
            )
        self.assertFalse(Announcement.objects.exists())

    def test_non_string_input_does_not_write(self):
        with self.assertRaises(ValidationError):
            create_announcement(
                category_id=self.category.pk,
                title=None,
                message=None,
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

    def test_same_title_is_allowed_in_a_different_category(self):
        other_category = Category.objects.create(name="WS09 Other Category")
        create_announcement(
            category_id=self.category.pk,
            title="Shared title",
            message="First category message",
        )
        item = create_announcement(
            category_id=other_category.pk,
            title="Shared title",
            message="Second category message",
        )
        self.assertEqual(Announcement.objects.count(), 2)
        self.assertEqual(item.category, other_category)

    def test_service_view_displays_duplicate_error_and_does_not_write(self):
        create_announcement(
            category_id=self.category.pk,
            title="Network Notice",
            message="First message",
        )
        before = Announcement.objects.count()
        response = self.client.post(
            reverse("announcement-create-service"),
            {
                "category": self.category.pk,
                "title": "network notice",
                "message": "Second message",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "already exists in the category",
        )
        self.assertEqual(Announcement.objects.count(), before)

    def test_service_view_creates_announcement_and_redirects(self):
        response = self.client.post(
            reverse("announcement-create-service"),
            {
                "category": self.category.pk,
                "title": "  Service View Notice  ",
                "message": "  Valid service view message  ",
            },
        )
        self.assertRedirects(
            response,
            reverse("announcement-list"),
        )
        item = Announcement.objects.get(title="Service View Notice")
        self.assertEqual(item.message, "Valid service view message")


class AdvancedQueryTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.news = Category.objects.create(name="WS07 News")
        cls.events = Category.objects.create(name="WS07 Events")
        cls.support = Category.objects.create(name="WS07 Support")

        Announcement.objects.create(
            category=cls.news,
            title="WS07 Campus update",
            message="A campus services update.",
        )
        Announcement.objects.create(
            category=cls.news,
            title="WS07 Network notice",
            message="Scheduled network maintenance.",
        )
        Announcement.objects.create(
            category=cls.events,
            title="WS07 Workshop registration",
            message="Registration is now open.",
        )
        Announcement.objects.create(
            category=cls.events,
            title="WS07 Community event",
            message="An event for the community.",
        )
        Announcement.objects.create(
            category=cls.support,
            title="WS07 Password guidance",
            message="Review account security.",
        )
        Announcement.objects.create(
            category=cls.support,
            title="WS07 Extra guidance",
            message="Additional support information.",
        )

    def test_category_and_case_insensitive_filtering(self):
        news = Announcement.objects.filter(
            title__startswith="WS07",
            category__name="WS07 News",
        )
        self.assertEqual(news.count(), 2)
        self.assertEqual(
            Announcement.objects.filter(title__icontains="UPDATE").count(),
            1,
        )

    def test_compound_q_filter(self):
        matching = Announcement.objects.filter(
            title__startswith="WS07",
        ).filter(
            Q(category__name="WS07 News")
            | Q(title__icontains="password")
        )
        self.assertEqual(matching.count(), 3)

    def test_grouped_and_single_aggregates(self):
        summary = dict(
            Category.objects.filter(name__startswith="WS07")
            .annotate(total=Count("announcements"))
            .values_list("name", "total")
        )
        self.assertEqual(
            summary,
            {
                "WS07 Events": 2,
                "WS07 News": 2,
                "WS07 Support": 2,
            },
        )
        result = Announcement.objects.filter(
            title__startswith="WS07"
        ).aggregate(total=Count("id"))
        self.assertEqual(result, {"total": 6})

    def test_database_field_length_annotation(self):
        long_titles = (
            Announcement.objects.filter(title__startswith="WS07")
            .annotate(title_length=Length("title"))
            .filter(title_length__gte=20)
        )
        self.assertTrue(long_titles.exists())

    def test_select_related_reduces_category_queries(self):
        base = Announcement.objects.filter(title__startswith="WS07").order_by(
            "pk"
        )

        with CaptureQueriesContext(connection) as without_related:
            rows = list(base)
            [row.category.name for row in rows]

        with CaptureQueriesContext(connection) as with_related:
            rows = list(base.select_related("category"))
            [row.category.name for row in rows]

        self.assertLess(len(with_related), len(without_related))

    def test_list_search(self):
        response = self.client.get(
            reverse("announcement-list"),
            {"q": "update"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "WS07 Campus update")
        self.assertNotContains(response, "WS07 Network notice")

    def test_category_filter_and_invalid_category(self):
        response = self.client.get(
            reverse("announcement-list"),
            {"category": str(self.news.pk)},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "WS07 Campus update")
        self.assertNotContains(response, "WS07 Workshop registration")

        response = self.client.get(
            reverse("announcement-list"),
            {"category": "abc"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["announcements"]), 0)

    def test_empty_search_and_pagination(self):
        response = self.client.get(
            reverse("announcement-list"),
            {"q": "record that does not exist"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No announcements yet.")

        response = self.client.get(
            reverse("announcement-list"),
            {"q": "WS07", "page": 2},
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["is_paginated"])

    def test_ws07_seed_command_is_repeatable(self):
        output = StringIO()
        call_command("seed_ws07", stdout=output)
        first_output = output.getvalue()
        self.assertIn("new announcements", first_output)

        output = StringIO()
        call_command("seed_ws07", stdout=output)
        self.assertIn("0 new announcements", output.getvalue())


class AllocationTransferTests(TestCase):
    def setUp(self):
        self.source = AllocationPool.objects.create(
            name="Test Source",
            available=10,
        )
        self.destination = AllocationPool.objects.create(
            name="Test Destination",
            available=2,
        )

    def assert_balances(self, source_expected, destination_expected):
        self.source.refresh_from_db()
        self.destination.refresh_from_db()
        self.assertEqual(self.source.available, source_expected)
        self.assertEqual(self.destination.available, destination_expected)

    def test_success_commits_all_three_changes(self):
        transfer = transfer_allocation(
            self.source.pk,
            self.destination.pk,
            3,
        )
        self.assert_balances(7, 5)
        self.assertEqual(AllocationTransfer.objects.count(), 1)
        self.assertEqual(transfer.quantity, 3)

    def test_insufficient_allocation_changes_nothing(self):
        with self.assertRaises(TransferError):
            transfer_allocation(self.source.pk, self.destination.pk, 11)
        self.assert_balances(10, 2)
        self.assertEqual(AllocationTransfer.objects.count(), 0)

    def test_same_pool_is_rejected(self):
        with self.assertRaises(TransferError):
            transfer_allocation(self.source.pk, self.source.pk, 1)
        self.assert_balances(10, 2)

    def test_invalid_quantity_is_rejected(self):
        for quantity in (0, -1, 1.5, True):
            with self.subTest(quantity=quantity):
                with self.assertRaises(TransferError):
                    transfer_allocation(
                        self.source.pk,
                        self.destination.pk,
                        quantity,
                    )
        self.assert_balances(10, 2)

    def test_failure_after_writes_rolls_back_both_updates(self):
        with self.assertRaises(RuntimeError):
            with transaction.atomic():
                AllocationPool.objects.filter(pk=self.source.pk).update(
                    available=F("available") - 3
                )
                AllocationPool.objects.filter(pk=self.destination.pk).update(
                    available=F("available") + 3
                )
                raise RuntimeError(
                    "Simulated failure before history insert"
                )

        self.assert_balances(10, 2)
        self.assertEqual(AllocationTransfer.objects.count(), 0)

    def test_database_constraint_rejects_zero_quantity(self):
        with self.assertRaises(IntegrityError):
            try:
                with transaction.atomic():
                    AllocationTransfer.objects.create(
                        source=self.source,
                        destination=self.destination,
                        quantity=0,
                    )
            except IntegrityError:
                raise
        self.assertEqual(AllocationTransfer.objects.count(), 0)


class AnnouncementMoveTransactionTests(TestCase):
    def setUp(self):
        self.source_category = Category.objects.create(
            name="WS08 News"
        )
        self.destination_category = Category.objects.create(
            name="WS08 Events"
        )
        self.announcement = Announcement.objects.create(
            category=self.source_category,
            title="WS08 transaction announcement",
            message="This announcement will be moved atomically.",
        )

    def test_move_updates_announcement_and_creates_audit_record(self):
        move = move_announcement(
            self.announcement.pk,
            self.destination_category.pk,
        )
        self.announcement.refresh_from_db()
        self.assertEqual(
            self.announcement.category,
            self.destination_category,
        )
        self.assertEqual(move.source_category, self.source_category)
        self.assertEqual(move.destination_category, self.destination_category)
        self.assertEqual(AnnouncementMove.objects.count(), 1)

    def test_invalid_move_changes_nothing(self):
        with self.assertRaises(AnnouncementMoveError):
            move_announcement(
                self.announcement.pk,
                self.source_category.pk,
            )
        self.announcement.refresh_from_db()
        self.assertEqual(
            self.announcement.category,
            self.source_category,
        )
        self.assertEqual(AnnouncementMove.objects.count(), 0)

    def test_mid_operation_failure_rolls_back_announcement_and_audit(self):
        with self.assertRaises(RuntimeError):
            with transaction.atomic():
                Announcement.objects.filter(pk=self.announcement.pk).update(
                    category=self.destination_category
                )
                AnnouncementMove.objects.create(
                    announcement=self.announcement,
                    source_category=self.source_category,
                    destination_category=self.destination_category,
                )
                raise RuntimeError(
                    "Simulated failure after category update"
                )

        self.announcement.refresh_from_db()
        self.assertEqual(
            self.announcement.category,
            self.source_category,
        )
        self.assertEqual(AnnouncementMove.objects.count(), 0)

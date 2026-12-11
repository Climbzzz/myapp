from django.contrib.auth import get_user_model
from django.db.models import Count, Q
from django.test import TestCase
from django.urls import reverse

from core.models import Announcement, Category


class SmokeTests(TestCase):
    def test_home_page_returns_success_and_database_query(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Announcement.objects.count(), 0)


class AnnouncementViewTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="WS10 Views")
        self.announcement = Announcement.objects.create(
            category=self.category,
            title="Original announcement",
            message="Original valid message",
        )

    def test_valid_create_post_creates_record_and_redirects(self):
        before = Announcement.objects.count()
        response = self.client.post(
            reverse("announcement-create"),
            {
                "category": self.category.pk,
                "title": "Valid created title",
                "message": "This is a valid message.",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Announcement.objects.count(), before + 1)

    def test_invalid_create_post_preserves_row_count(self):
        before = Announcement.objects.count()
        response = self.client.post(
            reverse("announcement-create"),
            {
                "category": self.category.pk,
                "title": "Hi",
                "message": "This is a valid message.",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "at least 5 characters")
        self.assertEqual(Announcement.objects.count(), before)

    def test_delete_post_removes_only_requested_record(self):
        before = Announcement.objects.count()
        response = self.client.post(
            reverse("announcement-delete", args=[self.announcement.pk]),
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Announcement.objects.count(), before - 1)

    def test_category_filter_and_search_are_combined(self):
        response = self.client.get(
            reverse("announcement-list"),
            {"category": str(self.category.pk), "q": "original"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Original announcement")

    def test_category_counts_use_advanced_aggregation(self):
        totals = dict(
            Category.objects.filter(pk=self.category.pk)
            .annotate(total=Count("announcements"))
            .values_list("name", "total")
        )
        self.assertEqual(totals, {"WS10 Views": 1})


class ServiceViewAuthorizationTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="WS10 Authorization")
        self.user = get_user_model().objects.create_user(
            username="ws10_user",
            password="test-only-password",
        )

    def test_anonymous_post_is_redirected_and_does_not_write(self):
        before = Announcement.objects.count()
        response = self.client.post(
            reverse("announcement-create-service"),
            {
                "category": self.category.pk,
                "title": "Unauthorized notice",
                "message": "This request must be rejected.",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Announcement.objects.count(), before)

    def test_authenticated_valid_post_creates_and_redirects(self):
        self.client.force_login(self.user)
        before = Announcement.objects.count()
        response = self.client.post(
            reverse("announcement-create-service"),
            {
                "category": self.category.pk,
                "title": "Authorized notice",
                "message": "This request is valid.",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Announcement.objects.count(), before + 1)

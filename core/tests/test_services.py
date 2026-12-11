from django.core.exceptions import ValidationError
from django.test import TestCase

from core.models import Announcement, Category
from core.services import create_announcement


class CreateAnnouncementServiceTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="WS10 Service Category")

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

    def test_whitespace_title_does_not_write(self):
        before = Announcement.objects.count()

        with self.assertRaises(ValidationError):
            create_announcement(
                category_id=self.category.pk,
                title="   ",
                message="Valid message",
            )

        self.assertEqual(Announcement.objects.count(), before)

    def test_unknown_category_does_not_write(self):
        before = Announcement.objects.count()

        with self.assertRaises(ValidationError):
            create_announcement(
                category_id=999999,
                title="Valid title",
                message="Valid message",
            )

        self.assertEqual(Announcement.objects.count(), before)

    def test_non_string_title_does_not_raise_attribute_error(self):
        before = Announcement.objects.count()

        with self.assertRaises(ValidationError):
            create_announcement(
                category_id=self.category.pk,
                title=None,
                message="Valid message",
            )

        self.assertEqual(Announcement.objects.count(), before)

    def test_same_title_is_allowed_in_different_category(self):
        other = Category.objects.create(name="WS10 Other Category")
        create_announcement(
            category_id=self.category.pk,
            title="Shared title",
            message="First message",
        )
        item = create_announcement(
            category_id=other.pk,
            title="Shared title",
            message="Second message",
        )

        self.assertEqual(item.category, other)
        self.assertEqual(Announcement.objects.count(), 2)

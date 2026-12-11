from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import SimpleTestCase, TestCase

from core.models import (
    AllocationTransfer,
    AllocationPool,
    Announcement,
    Category,
)


class SanityTests(SimpleTestCase):
    def test_python_string_normalization(self):
        title = "  Database reliability  "
        self.assertEqual(title.strip(), "Database reliability")


class AnnouncementValidationTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Testing")

    def test_blank_title_rejected_by_model_validation(self):
        item = Announcement(
            category=self.category,
            title="",
            message="Valid message",
        )
        with self.assertRaises(ValidationError):
            item.full_clean()

    def test_category_name_is_unique_in_database(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Category.objects.create(name="Testing")

        self.assertEqual(Category.objects.filter(name="Testing").count(), 1)


class AllocationConstraintTests(TestCase):
    def test_zero_quantity_is_rejected_by_database_constraint(self):
        source = AllocationPool.objects.create(name="Source", available=10)
        destination = AllocationPool.objects.create(
            name="Destination",
            available=2,
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                AllocationTransfer.objects.create(
                    source=source,
                    destination=destination,
                    quantity=0,
                )

        self.assertEqual(AllocationTransfer.objects.count(), 0)


class DemoDataTests(TestCase):
    def test_seed_ws11_command_is_repeatable(self):
        call_command("seed_ws11")
        first_count = Announcement.objects.count()
        call_command("seed_ws11")

        self.assertEqual(Announcement.objects.count(), first_count)
        self.assertTrue(
            Announcement.objects.filter(
                title="WS11 Synthetic Persistence Sample",
            ).exists()
        )

from django.test import TestCase
from django.db import transaction
from django.db.models import F

from core.models import (
    AllocationPool,
    AllocationTransfer,
    Announcement,
    AnnouncementMove,
    Category,
)
from core.services import (
    AnnouncementMoveError,
    TransferError,
    move_announcement,
    transfer_allocation,
)


class AllocationRollbackTests(TestCase):
    def setUp(self):
        self.source = AllocationPool.objects.create(
            name="WS10 Source",
            available=10,
        )
        self.destination = AllocationPool.objects.create(
            name="WS10 Destination",
            available=2,
        )

    def test_successful_transfer_commits_all_changes(self):
        transfer = transfer_allocation(
            self.source.pk,
            self.destination.pk,
            3,
        )
        self.source.refresh_from_db()
        self.destination.refresh_from_db()

        self.assertEqual(self.source.available, 7)
        self.assertEqual(self.destination.available, 5)
        self.assertEqual(AllocationTransfer.objects.count(), 1)
        self.assertEqual(transfer.quantity, 3)

    def test_rejected_transfer_preserves_all_state(self):
        before_transfer_count = AllocationTransfer.objects.count()

        with self.assertRaises(TransferError):
            transfer_allocation(
                self.source.pk,
                self.destination.pk,
                11,
            )

        self.source.refresh_from_db()
        self.destination.refresh_from_db()
        self.assertEqual(self.source.available, 10)
        self.assertEqual(self.destination.available, 2)
        self.assertEqual(
            AllocationTransfer.objects.count(),
            before_transfer_count,
        )

    def test_mid_operation_failure_rolls_back_both_updates(self):
        with self.assertRaises(RuntimeError):
            with transaction.atomic():
                AllocationPool.objects.filter(pk=self.source.pk).update(
                    available=F("available") - 3,
                )
                AllocationPool.objects.filter(pk=self.destination.pk).update(
                    available=F("available") + 3,
                )
                raise RuntimeError("Simulated workflow failure")

        self.source.refresh_from_db()
        self.destination.refresh_from_db()
        self.assertEqual(self.source.available, 10)
        self.assertEqual(self.destination.available, 2)
        self.assertEqual(AllocationTransfer.objects.count(), 0)


class AnnouncementMoveRollbackTests(TestCase):
    def setUp(self):
        self.source = Category.objects.create(name="WS10 News")
        self.destination = Category.objects.create(name="WS10 Events")
        self.announcement = Announcement.objects.create(
            category=self.source,
            title="WS10 transactional notice",
            message="This state must remain consistent.",
        )

    def test_move_commits_category_and_audit_record(self):
        move = move_announcement(
            self.announcement.pk,
            self.destination.pk,
        )
        self.announcement.refresh_from_db()

        self.assertEqual(self.announcement.category, self.destination)
        self.assertEqual(move.source_category, self.source)
        self.assertEqual(move.destination_category, self.destination)
        self.assertEqual(AnnouncementMove.objects.count(), 1)

    def test_invalid_move_changes_nothing(self):
        before_move_count = AnnouncementMove.objects.count()

        with self.assertRaises(AnnouncementMoveError):
            move_announcement(
                self.announcement.pk,
                self.source.pk,
            )

        self.announcement.refresh_from_db()
        self.assertEqual(self.announcement.category, self.source)
        self.assertEqual(
            AnnouncementMove.objects.count(),
            before_move_count,
        )

    def test_mid_operation_failure_rolls_back_category_and_audit(self):
        with self.assertRaises(RuntimeError):
            with transaction.atomic():
                Announcement.objects.filter(pk=self.announcement.pk).update(
                    category=self.destination,
                )
                AnnouncementMove.objects.create(
                    announcement=self.announcement,
                    source_category=self.source,
                    destination_category=self.destination,
                )
                raise RuntimeError("Simulated failure after category write")

        self.announcement.refresh_from_db()
        self.assertEqual(self.announcement.category, self.source)
        self.assertEqual(AnnouncementMove.objects.count(), 0)

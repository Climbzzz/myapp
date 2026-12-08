# core/models.py — reference model shape (do not duplicate existing classes)
from django.db import models
from django.db.models import Q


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


class AllocationPool(models.Model):
    name = models.CharField(max_length=80, unique=True)
    available = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.name}: {self.available}"


class AllocationTransfer(models.Model):
    source = models.ForeignKey(
        AllocationPool,
        on_delete=models.PROTECT,
        related_name="outgoing_transfers",
    )
    destination = models.ForeignKey(
        AllocationPool,
        on_delete=models.PROTECT,
        related_name="incoming_transfers",
    )
    quantity = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(quantity__gt=0),
                name="ws08_transfer_positive_quantity",
            ),
            models.CheckConstraint(
                condition=~Q(source=models.F("destination")),
                name="ws08_transfer_distinct_pools",
            ),
        ]


class AnnouncementMove(models.Model):
    announcement = models.ForeignKey(
        Announcement,
        on_delete=models.CASCADE,
        related_name="category_moves",
    )
    source_category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="outgoing_announcement_moves",
    )
    destination_category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="incoming_announcement_moves",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=~Q(source_category=models.F("destination_category")),
                name="ws08_announcement_move_distinct_categories",
            ),
        ]

    def __str__(self):
        return f"{self.announcement.title}: {self.source_category} -> {self.destination_category}"

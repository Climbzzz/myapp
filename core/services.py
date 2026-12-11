from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import F
import logging

from .models import (
    AllocationPool,
    AllocationTransfer,
    Announcement,
    AnnouncementMove,
    Category,
)

logger = logging.getLogger(__name__)


class TransferError(ValueError):
    """The requested allocation transfer violates a business rule."""


def transfer_allocation(source_id: int, destination_id: int, quantity: int):
    if type(quantity) is not int or quantity <= 0:
        raise TransferError("Quantity must be a positive integer.")
    if source_id == destination_id:
        raise TransferError("Source and destination must differ.")

    with transaction.atomic():
        pools = {
            pool.pk: pool
            for pool in AllocationPool.objects.select_for_update()
            .filter(pk__in=[source_id, destination_id])
            .order_by("pk")
        }

        if len(pools) != 2:
            raise TransferError("Both allocation pools must exist.")

        source = pools[source_id]
        destination = pools[destination_id]

        if source.available < quantity:
            raise TransferError("Insufficient available allocation.")

        AllocationPool.objects.filter(pk=source_id).update(
            available=F("available") - quantity
        )
        AllocationPool.objects.filter(pk=destination_id).update(
            available=F("available") + quantity
        )

        transfer = AllocationTransfer.objects.create(
            source_id=source_id,
            destination_id=destination_id,
            quantity=quantity,
        )

    return transfer


class AnnouncementMoveError(ValueError):
    """An announcement cannot be moved under this category change."""


def move_announcement(announcement_id: int, destination_category_id: int):
    if not destination_category_id:
        raise AnnouncementMoveError("A destination category is required.")

    with transaction.atomic():
        locked = Announcement.objects.select_for_update().select_related(
            "category"
        ).filter(pk=announcement_id).first()
        if locked is None:
            raise AnnouncementMoveError("Announcement does not exist.")

        source_category = locked.category
        if source_category.pk == destination_category_id:
            raise AnnouncementMoveError(
                "Announcement is already in that category."
            )

        destination = locked.category.__class__.objects.select_for_update().filter(
            pk=destination_category_id
        ).first()
        if destination is None:
            raise AnnouncementMoveError("Destination category does not exist.")

        locked.category = destination
        locked.save(update_fields=["category"])
        move = AnnouncementMove.objects.create(
            announcement=locked,
            source_category=source_category,
            destination_category=destination,
        )

    return move


def create_announcement(*, category_id: int, title: str, message: str):
    """Create one validated announcement or raise ValidationError."""
    logger.info(
        "Processing announcement creation for category_id=%s",
        category_id,
    )
    clean_title = title.strip() if isinstance(title, str) else ""
    clean_message = message.strip() if isinstance(message, str) else ""

    if not clean_title:
        raise ValidationError("An announcement title is required.")
    if not clean_message:
        raise ValidationError("An announcement message is required.")

    with transaction.atomic():
        try:
            category = Category.objects.get(pk=category_id)
        except (Category.DoesNotExist, ValueError, TypeError):
            raise ValidationError("Choose an existing category.")

        duplicate_exists = Announcement.objects.filter(
            category=category,
            title__iexact=clean_title,
        ).exists()
        if duplicate_exists:
            raise ValidationError(
                "An announcement with this title already exists in the category."
            )

        announcement = Announcement(
            category=category,
            title=clean_title,
            message=clean_message,
        )
        announcement.full_clean()
        announcement.save()

    return announcement

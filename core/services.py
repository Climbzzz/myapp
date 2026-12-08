from django.db import transaction
from django.db.models import F

from .models import (
    AllocationPool,
    AllocationTransfer,
    Announcement,
    AnnouncementMove,
)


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

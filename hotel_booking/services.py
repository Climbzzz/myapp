from django.db import transaction
from django.core.exceptions import ValidationError

from .models import Reservation, ReservationLog


@transaction.atomic
def create_reservation(
    guest, room, check_in, check_out,
    fail_after_reservation=False
):
    if check_out <= check_in:
        raise ValidationError(
            "Check-out must be after check-in."
        )

    overlapping = Reservation.objects.filter(
        room=room,
        check_in__lt=check_out,
        check_out__gt=check_in,
        status="Booked"
    ).exists()

    if overlapping:
        raise ValidationError(
            "This room is already booked for those dates."
        )

    # First database write
    reservation = Reservation.objects.create(
        guest=guest,
        room=room,
        check_in=check_in,
        check_out=check_out,
        status="Booked"
    )

    # Simulate a failure to test rollback
    if fail_after_reservation:
        raise RuntimeError(
            "Simulated failure after reservation creation."
        )

    # Second database write
    ReservationLog.objects.create(
        reservation=reservation,
        action="Created"
    )

    return reservation
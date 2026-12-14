from django.shortcuts import render, redirect
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404
from django.db.models import Q

from .models import Reservation
from .forms import ReservationForm
from .services import create_reservation


def reservation_list(request):
    search = request.GET.get("search", "").strip()
    status = request.GET.get("status", "").strip()

    reservations = Reservation.objects.select_related(
        "guest", "room"
    ).order_by("check_in")

    if search:
        reservations = reservations.filter(
            Q(guest__first_name__icontains=search) |
            Q(guest__last_name__icontains=search) |
            Q(room__room_number__icontains=search)
        )

    if status in ["Booked", "Cancelled"]:
        reservations = reservations.filter(status=status)

    return render(
        request,
        "hotel_booking/reservation_list.html",
        {
            "reservations": reservations,
            "search": search,
            "status": status,
        }
    )


def reservation_create(request):
    if request.method == "POST":
        form = ReservationForm(request.POST)

        if form.is_valid():
            try:
                create_reservation(
                    guest=form.cleaned_data["guest"],
                    room=form.cleaned_data["room"],
                    check_in=form.cleaned_data["check_in"],
                    check_out=form.cleaned_data["check_out"],
                )

                return redirect(
                    "hotel_booking:reservation_list"
                )

            except ValidationError as error:
                form.add_error(None, error)

    else:
        form = ReservationForm()

    return render(
        request,
        "hotel_booking/reservation_form.html",
        {"form": form}
    )

def reservation_edit(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk)

    if request.method == "POST":
        form = ReservationForm(request.POST, instance=reservation)

        if form.is_valid():
            guest = form.cleaned_data["guest"]
            room = form.cleaned_data["room"]
            check_in = form.cleaned_data["check_in"]
            check_out = form.cleaned_data["check_out"]

            if check_out <= check_in:
                form.add_error(
                    None,
                    "Check-out must be after check-in."
                )
            elif Reservation.objects.filter(
                room=room,
                check_in__lt=check_out,
                check_out__gt=check_in,
                status="Booked"
            ).exclude(pk=reservation.pk).exists():
                form.add_error(
                    None,
                    "This room is already booked for those dates."
                )
            else:
                reservation.guest = guest
                reservation.room = room
                reservation.check_in = check_in
                reservation.check_out = check_out
                reservation.save()

                return redirect("hotel_booking:reservation_list")
    else:
        form = ReservationForm(instance=reservation)

    return render(
        request,
        "hotel_booking/reservation_form.html",
        {"form": form, "editing": True}
    )

from django.views.decorators.http import require_POST


@require_POST
def reservation_cancel(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk)
    reservation.status = "Cancelled"
    reservation.save(update_fields=["status"])

    return redirect("hotel_booking:reservation_list")
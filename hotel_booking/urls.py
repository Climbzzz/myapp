from django.urls import path
from . import views

app_name = "hotel_booking"

urlpatterns = [
    path(
        "reservations/",
        views.reservation_list,
        name="reservation_list"
    ),

    path(
        "reservations/new/",
        views.reservation_create,
        name="reservation_create"
    ),

    path(
        "reservations/<int:pk>/edit/",
        views.reservation_edit,
        name="reservation_edit"
    ),

    path(
        "reservations/<int:pk>/cancel/",
        views.reservation_cancel,
        name="reservation_cancel"
    ),
]
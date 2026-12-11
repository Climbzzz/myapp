from django.db import models


class Guest(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20)


class Room(models.Model):
    room_number = models.CharField(max_length=10, unique=True)
    room_type = models.CharField(max_length=50)
    nightly_rate = models.DecimalField(max_digits=8, decimal_places=2)


class Reservation(models.Model):
    guest = models.ForeignKey(
        Guest,
        on_delete=models.CASCADE
    )

    room = models.ForeignKey(
        Room,
        on_delete=models.PROTECT
    )

    check_in = models.DateField()

    check_out = models.DateField()

    status = models.CharField(
        max_length=20,
        default="Booked"
    )
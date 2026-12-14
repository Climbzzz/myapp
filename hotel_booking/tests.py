from datetime import date

from django.core.exceptions import ValidationError
from django.test import TestCase

from .models import Guest, Room, Reservation, ReservationLog
from .services import create_reservation


class ReservationServiceTests(TestCase):

    def setUp(self):
        self.guest = Guest.objects.create(
            first_name="John",
            last_name="Smith",
            email="john@test.com",
            phone="902-555-0101"
        )

        self.room = Room.objects.create(
            room_number="101",
            room_type="Standard",
            nightly_rate="149.99"
        )

    def test_valid_reservation(self):
        reservation = create_reservation(
            self.guest,
            self.room,
            date(2027, 2, 1),
            date(2027, 2, 5)
        )

        self.assertEqual(Reservation.objects.count(), 1)
        self.assertEqual(reservation.status, "Booked")

    def test_overlapping_reservation(self):
        create_reservation(
            self.guest,
            self.room,
            date(2027, 2, 1),
            date(2027, 2, 5)
        )

        with self.assertRaises(ValidationError):
            create_reservation(
                self.guest,
                self.room,
                date(2027, 2, 3),
                date(2027, 2, 6)
            )

        self.assertEqual(Reservation.objects.count(), 1)

    def test_invalid_dates(self):
        with self.assertRaises(ValidationError):
            create_reservation(
                self.guest,
                self.room,
                date(2027, 3, 10),
                date(2027, 3, 5)
            )

        self.assertEqual(Reservation.objects.count(), 0)

    def test_same_day_checkout_and_checkin(self):
        reservation = create_reservation(
            self.guest,
            self.room,
            date(2027, 2, 1),
            date(2027, 2, 5)
        )

        second_reservation = create_reservation(
            self.guest,
            self.room,
            date(2027, 2, 5),
            date(2027, 2, 8)
        )

        self.assertEqual(Reservation.objects.count(), 2)

    def test_duplicate_room_number(self):
        from django.db import IntegrityError

        with self.assertRaises(IntegrityError):
            Room.objects.create(
                room_number="101",
                room_type="Deluxe",
                nightly_rate="229.99"
            )

    def test_reservation_relationship(self):
        reservation = create_reservation(
            self.guest,
            self.room,
            date(2027, 2, 1),
            date(2027, 2, 5)
        )

        self.assertEqual(reservation.guest, self.guest)
        self.assertEqual(reservation.room, self.room)

    def test_transaction_rollback(self):
        before_reservations = Reservation.objects.count()
        before_logs = ReservationLog.objects.count()

        with self.assertRaises(RuntimeError):
            create_reservation(
                self.guest,
                self.room,
                date(2027, 6, 1),
                date(2027, 6, 5),
                fail_after_reservation=True
            )

        self.assertEqual(
            Reservation.objects.count(),
            before_reservations
        )

        self.assertEqual(
            ReservationLog.objects.count(),
            before_logs
        )

    def test_reservation_creates_log(self):
        reservation = create_reservation(
            self.guest,
            self.room,
            date(2027, 7, 1),
            date(2027, 7, 5)
        )

        self.assertEqual(
            ReservationLog.objects.filter(
                reservation=reservation,
                action="Created"
            ).count(),
            1
        )
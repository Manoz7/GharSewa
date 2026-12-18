
from datetime import timedelta

from django.urls import reverse
from django.utils import timezone

from home.models import Booking

from .base import BaseTestCase


class BookingTests(BaseTestCase):

    def test_booking_page(self):

        self.client.force_login(self.customer_user)

        response = self.client.get(
            reverse(
                'booking',
                args=[self.provider_user.pk]
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_create_booking(self):

        self.client.force_login(self.customer_user)

        previous_count = Booking.objects.count()

        booking_date = (
            timezone.localdate() + timedelta(days=10)
        )

        response = self.client.post(
            reverse(
                'booking',
                args=[self.provider_user.pk]
            ),
            {
                'name': 'Test Customer',
                'phone': '9800000001',
                'address': 'Kathmandu',
                'date': booking_date.isoformat(),
                'day': '2',
                'hour': '2-4',
            }
        )

        self.assertRedirects(
            response,
            reverse('booking_details')
        )

        self.assertEqual(
            Booking.objects.count(),
            previous_count + 1
        )

    def test_customer_booking_history(self):

        self.client.force_login(self.customer_user)

        response = self.client.get(
            reverse('booking_details')
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            self.booking,
            response.context['books']
        )

    def test_provider_booking_history(self):

        self.client.force_login(self.provider_user)

        response = self.client.get(
            reverse('user_booking')
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            self.booking,
            response.context['books']
        )

    def test_accept_booking(self):

        self.client.force_login(self.provider_user)

        self.client.post(
            reverse(
                'accept_confirmation',
                args=[self.booking.pk]
            )
        )

        self.booking.refresh_from_db()

        self.assertEqual(
            self.booking.status.status,
            'Accept'
        )

    def test_reject_booking(self):

        self.client.force_login(self.provider_user)

        self.client.post(
            reverse(
                'spcancel_booking',
                args=[self.booking.pk]
            )
        )

        self.booking.refresh_from_db()

        self.assertEqual(
            self.booking.status.status,
            'Reject'
        )

    def test_cancel_booking(self):

        self.client.force_login(self.customer_user)

        self.client.post(
            reverse(
                'cancel_booking',
                args=[self.booking.pk]
            )
        )

        self.assertFalse(
            Booking.objects.filter(
                pk=self.booking.pk
            ).exists()
        )

    def test_cannot_cancel_accepted_booking(self):

        self.booking.status = self.accepted
        self.booking.save()

        self.client.force_login(self.customer_user)

        self.client.post(
            reverse(
                'cancel_booking',
                args=[self.booking.pk]
            )
        )

        self.assertTrue(
            Booking.objects.filter(
                pk=self.booking.pk
            ).exists()
        )

    def test_past_booking_date(self):

        self.client.force_login(self.customer_user)

        previous_count = Booking.objects.count()

        past_date = (
            timezone.localdate() - timedelta(days=5)
        )

        self.client.post(
            reverse(
                'booking',
                args=[self.provider_user.pk]
            ),
            {
                'name': 'Test Customer',
                'phone': '9800000001',
                'address': 'Kathmandu',
                'date': past_date.isoformat(),
                'day': '2',
                'hour': '2-4',
            }
        )

        self.assertEqual(
            Booking.objects.count(),
            previous_count
        )

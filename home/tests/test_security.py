
from django.test import Client
from django.urls import reverse
from django.contrib.auth.models import User

from home.models import Booking, Customer, Service

from .base import BaseTestCase


class SecurityTests(BaseTestCase):

    def test_anonymous_admin_access(self):

        response = self.client.get(
            reverse('dashboard')
        )

        self.assertEqual(response.status_code, 302)

        self.assertTrue(
            response.url.startswith(
                reverse('admin_login')
            )
        )

    def test_customer_admin_access(self):

        self.client.force_login(self.customer_user)

        response = self.client.get(
            reverse('dashboard'),
            follow=True
        )

        self.assertEqual(response.status_code, 403)

    def test_public_admin_registration_blocked(self):

        previous_count = User.objects.filter(
            is_superuser=True
        ).count()

        self.client.post(
            reverse('admin_register'),
            {
                'admin_username': 'unauthorizedadmin',
                'admin_email': 'unknown@example.com',
                'pw1': 'Unauthorized@2026',
                'pw2': 'Unauthorized@2026',
                'a_fname': 'Unauthorized',
                'a_lname': 'User',
            }
        )

        self.assertEqual(
            User.objects.filter(
                is_superuser=True
            ).count(),
            previous_count
        )

    def test_delete_service_requires_post(self):

        self.client.force_login(self.admin)

        response = self.client.get(
            reverse(
                'deleteService',
                args=[self.service.pk]
            )
        )

        self.assertEqual(response.status_code, 405)

        self.assertTrue(
            Service.objects.filter(
                pk=self.service.pk
            ).exists()
        )

    def test_customer_cannot_delete_service(self):

        self.client.force_login(self.customer_user)

        self.client.post(
            reverse(
                'deleteService',
                args=[self.service.pk]
            )
        )

        self.assertTrue(
            Service.objects.filter(
                pk=self.service.pk
            ).exists()
        )

    def test_csrf_protection(self):

        csrf_client = Client(
            enforce_csrf_checks=True
        )

        csrf_client.force_login(self.admin)

        response = csrf_client.post(
            reverse(
                'deleteService',
                args=[self.service.pk]
            )
        )

        self.assertEqual(response.status_code, 403)

    def test_booking_ownership(self):

        other_user = User.objects.create_user(
            username='othercustomer',
            password='OtherTest@2026'
        )

        Customer.objects.create(user=other_user)

        self.client.force_login(other_user)

        response = self.client.get(
            reverse(
                'booking_status',
                args=[self.booking.pk]
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_cannot_cancel_another_customers_booking(self):

        other_user = User.objects.create_user(
            username='anothercustomer',
            password='AnotherTest@2026'
        )

        Customer.objects.create(user=other_user)

        self.client.force_login(other_user)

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

    def test_booking_confirmation_requires_post(self):

        self.client.force_login(self.provider_user)

        response = self.client.get(
            reverse(
                'accept_confirmation',
                args=[self.booking.pk]
            )
        )

        self.assertEqual(response.status_code, 405)

        self.booking.refresh_from_db()

        self.assertEqual(
            self.booking.status.status,
            'pending'
        )

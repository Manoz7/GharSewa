
from .base import BaseTestCase

from home.models import Customer, Service, Booking


class ModelTests(BaseTestCase):

    def test_service_creation(self):

        self.assertEqual(
            self.service.service_name,
            'Plumbing'
        )

        self.assertTrue(
            Service.objects.filter(
                pk=self.service.pk
            ).exists()
        )

    def test_customer_relationship(self):

        self.assertEqual(
            self.customer.user,
            self.customer_user
        )

    def test_provider_relationships(self):

        self.assertEqual(
            self.provider.service,
            self.service
        )

        self.assertEqual(
            self.provider.city,
            self.city
        )

        self.assertEqual(
            self.provider.status,
            self.accepted
        )

    def test_booking_relationships(self):

        self.assertEqual(
            self.booking.customer,
            self.customer
        )

        self.assertEqual(
            self.booking.user,
            self.provider
        )

    def test_booking_initial_status(self):

        self.assertEqual(
            self.booking.status.status,
            'pending'
        )

    def test_customer_string_representation(self):

        self.assertEqual(
            str(self.customer),
            'testcustomer'
        )

    def test_service_string_representation(self):

        self.assertEqual(
            str(self.service),
            'Plumbing'
        )

    def test_booking_string_representation(self):

        self.assertIsInstance(
            str(self.booking),
            str
        )

    def test_nullable_customer_user(self):

        customer = Customer.objects.create()

        self.assertIsInstance(
            str(customer),
            str
        )

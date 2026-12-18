
from datetime import timedelta

from django.test import TestCase
from django.contrib.auth.models import User
from django.utils import timezone

from home.models import (
    City,
    Status,
    Customer,
    Service,
    Service_Man,
    Booking,
)


class BaseTestCase(TestCase):

    @classmethod
    def setUpTestData(cls):

        # Booking and provider statuses

        cls.pending = Status.objects.create(
            status='pending'
        )

        cls.accepted = Status.objects.create(
            status='Accept'
        )

        cls.rejected = Status.objects.create(
            status='Reject'
        )

        # City

        cls.city = City.objects.create(
            city='Kathmandu'
        )

        # Service

        cls.service = Service.objects.create(
            service_name='Plumbing',
            service_desc='Professional plumbing services'
        )

        # Administrator

        cls.admin = User.objects.create_superuser(
            username='testadmin',
            email='admin@example.com',
            password='AdminTest@2026'
        )

        # Customer account

        cls.customer_user = User.objects.create_user(
            username='testcustomer',
            email='customer@example.com',
            password='CustomerTest@2026',
            first_name='Test',
            last_name='Customer'
        )

        cls.customer = Customer.objects.create(
            user=cls.customer_user,
            phone='9800000001',
            address='Kathmandu'
        )

        # Approved provider account

        cls.provider_user = User.objects.create_user(
            username='testprovider',
            email='provider@example.com',
            password='ProviderTest@2026',
            first_name='Test',
            last_name='Provider'
        )

        cls.provider = Service_Man.objects.create(
            user=cls.provider_user,
            service=cls.service,
            city=cls.city,
            status=cls.accepted,
            experience=5,
            phone='9800000002',
            address='Kathmandu'
        )

        # Pending provider account

        cls.pending_user = User.objects.create_user(
            username='pendingprovider',
            password='PendingTest@2026'
        )

        cls.pending_provider = Service_Man.objects.create(
            user=cls.pending_user,
            service=cls.service,
            city=cls.city,
            status=cls.pending,
            experience=2
        )

        # Existing booking

        cls.booking = Booking.objects.create(
            customer=cls.customer,
            user=cls.provider,
            status=cls.pending,
            book_date=timezone.localdate() + timedelta(days=5),
            book_days='2',
            book_hours='2-4'
        )

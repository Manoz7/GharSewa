
from django.urls import reverse

from .base import BaseTestCase


class AdminTests(BaseTestCase):

    def setUp(self):

        self.client.force_login(self.admin)

    def test_dashboard(self):

        response = self.client.get(
            reverse('dashboard')
        )

        self.assertEqual(response.status_code, 200)

        self.assertTemplateUsed(
            response,
            'admin/dashboard.html'
        )

    def test_all_admin_pages(self):

        routes = [
            'dashboard',
            'allservices',
            'allusers',
            'allcustomers',
            'admin_booking',
            'city_list',
            'feedback',
            'admin_profile',
            'notification',
        ]

        for route in routes:

            with self.subTest(route=route):

                response = self.client.get(
                    reverse(route)
                )

                self.assertEqual(
                    response.status_code,
                    200,
                    msg=f'{route} failed'
                )

    def test_approve_provider(self):

        self.client.post(
            reverse(
                'acceptUser',
                args=[self.pending_provider.pk]
            )
        )

        self.pending_provider.refresh_from_db()

        self.assertEqual(
            self.pending_provider.status.status,
            'Accept'
        )

    def test_notifications(self):

        response = self.client.get(
            reverse('notification')
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            self.pending_provider,
            response.context['new']
        )

    def test_approved_provider_removed_from_notifications(self):

        self.client.post(
            reverse(
                'acceptUser',
                args=[self.pending_provider.pk]
            ),
            {'source': 'notification'}
        )

        response = self.client.get(
            reverse('notification')
        )

        self.assertNotIn(
            self.pending_provider,
            response.context['new']
        )

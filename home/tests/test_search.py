
from django.urls import reverse

from .base import BaseTestCase


class SearchTests(BaseTestCase):

    def test_service_search(self):

        response = self.client.get(
            reverse('search'),
            {'search': 'Plumbing'}
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            self.service,
            response.context['service']
        )

    def test_search_no_results(self):

        response = self.client.get(
            reverse('search'),
            {'search': 'NonexistentService'}
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.context['service'].count(),
            0
        )

    def test_empty_search(self):

        response = self.client.get(
            reverse('search'),
            {'search': ''}
        )

        self.assertEqual(response.status_code, 200)

    def test_provider_search(self):

        response = self.client.post(
            reverse('search_user'),
            {
                'city': self.city.pk,
                'service': self.service.pk,
            }
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            self.provider,
            response.context['users']
        )

    def test_pending_provider_hidden(self):

        response = self.client.post(
            reverse('search_user'),
            {
                'city': self.city.pk,
                'service': self.service.pk,
            }
        )

        self.assertNotIn(
            self.pending_provider,
            response.context['users']
        )

    def test_invalid_search_parameters(self):

        response = self.client.post(
            reverse('search_user'),
            {
                'city': 'none',
                'service': 'none',
            }
        )

        self.assertEqual(response.status_code, 200)

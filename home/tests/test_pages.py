
from django.urls import reverse

from .base import BaseTestCase


class PublicPageTests(BaseTestCase):

    def test_homepage(self):

        response = self.client.get(reverse('index'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'index.html')

    def test_about_page(self):

        response = self.client.get(reverse('about'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'about.html')

    def test_contact_page(self):

        response = self.client.get(reverse('contact'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'contact.html')

    def test_services_page(self):

        response = self.client.get(reverse('services'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'services.html')
        self.assertContains(response, 'Plumbing')

    def test_service_details_page(self):

        response = self.client.get(
            reverse(
                'serviceView',
                args=[self.service.pk]
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            'service_view.html'
        )

    def test_login_page(self):

        response = self.client.get(reverse('login'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            'login_register.html'
        )

    def test_customer_registration_page(self):

        response = self.client.get(
            reverse('customer_register')
        )

        self.assertEqual(response.status_code, 200)

    def test_provider_registration_page(self):

        response = self.client.get(
            reverse('user_register')
        )

        self.assertEqual(response.status_code, 200)

    def test_error_page(self):

        response = self.client.get(reverse('error'))

        self.assertEqual(response.status_code, 403)

    def test_nonexistent_service(self):

        response = self.client.get(
            reverse('serviceView', args=[999999])
        )

        self.assertEqual(response.status_code, 404)

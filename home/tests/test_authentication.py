
from django.urls import reverse

from .base import BaseTestCase


class AuthenticationTests(BaseTestCase):

    def test_customer_login(self):

        response = self.client.post(
            reverse('login'),
            {
                'loginusername': 'testcustomer',
                'loginpass': 'CustomerTest@2026',
            }
        )

        self.assertRedirects(response, reverse('index'))

        self.assertIn(
            '_auth_user_id',
            self.client.session
        )

    def test_approved_provider_login(self):

        response = self.client.post(
            reverse('login'),
            {
                'loginusername': 'testprovider',
                'loginpass': 'ProviderTest@2026',
            }
        )

        self.assertRedirects(response, reverse('index'))

        self.assertIn(
            '_auth_user_id',
            self.client.session
        )

    def test_pending_provider_cannot_login(self):

        response = self.client.post(
            reverse('login'),
            {
                'loginusername': 'pendingprovider',
                'loginpass': 'PendingTest@2026',
            }
        )

        self.assertRedirects(response, reverse('login'))

        self.assertNotIn(
            '_auth_user_id',
            self.client.session
        )

    def test_invalid_password(self):

        self.client.post(
            reverse('login'),
            {
                'loginusername': 'testcustomer',
                'loginpass': 'wrongpassword',
            }
        )

        self.assertNotIn(
            '_auth_user_id',
            self.client.session
        )

    def test_admin_login(self):

        response = self.client.post(
            reverse('admin_login'),
            {
                'logusername': 'testadmin',
                'logpass': 'AdminTest@2026',
            }
        )

        self.assertRedirects(
            response,
            reverse('dashboard')
        )

    def test_customer_cannot_login_as_admin(self):

        self.client.post(
            reverse('admin_login'),
            {
                'logusername': 'testcustomer',
                'logpass': 'CustomerTest@2026',
            }
        )

        self.assertNotIn(
            '_auth_user_id',
            self.client.session
        )

    def test_logout(self):

        self.client.force_login(self.customer_user)

        self.client.get(reverse('logout'))

        self.assertNotIn(
            '_auth_user_id',
            self.client.session
        )

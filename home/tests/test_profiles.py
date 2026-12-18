from tempfile import TemporaryDirectory
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse
from .base import BaseTestCase


class ProfileTests(BaseTestCase):
    def data(self):
        return dict(username='updateduser', email='updated@example.com', fname='Updated', lname='Person', phone='123456789', address='New address', exp='8', service=self.service.pk, city=self.city.pk)

    def test_profile_roles(self):
        for user, profile, page in [(self.customer_user,self.customer,False),(self.provider_user,self.provider,True)]:
            with self.subTest(user=user.username):
                self.client.force_login(user)
                response = self.client.get(reverse('profile'))
                self.assertEqual(response.context['profile'],profile)
                self.assertEqual(response.context['page'],page)
                response = self.client.get(reverse('editprofile'))
                self.assertEqual(response.status_code,200)
                self.assertEqual(response.context['user'],profile)

    def test_admin_profile_redirect(self):
        self.client.force_login(self.admin)
        for route in ('profile','editprofile'):
            self.assertRedirects(self.client.get(reverse(route)),reverse('admin_profile'))

    def test_missing_profile(self):
        user = User.objects.create_user(username='unlinked')
        self.client.force_login(user)
        for route in ('profile','editprofile'):
            self.assertRedirects(self.client.get(reverse(route)),reverse('error'),target_status_code=403)

    def test_update_customer(self):
        self.client.force_login(self.customer_user)
        self.assertRedirects(self.client.post(reverse('editprofile'),self.data()),reverse('profile'))
        self.customer_user.refresh_from_db(); self.customer.refresh_from_db()
        self.assertEqual(self.customer_user.username,'updateduser')
        self.assertEqual(self.customer_user.email,'updated@example.com')
        self.assertEqual(self.customer.address,'New address')

    def test_update_provider_with_uploads(self):
        self.client.force_login(self.provider_user)
        with TemporaryDirectory() as media, override_settings(MEDIA_ROOT=media):
            data = self.data()
            # A valid one-pixel GIF, stored by the ImageField.
            data['image'] = SimpleUploadedFile('avatar.gif',bytes.fromhex('47494638396101000100800000000000ffffff21f90401000000002c00000000010001000002024401003b'),content_type='image/gif')
            data['cert'] = SimpleUploadedFile('certificate.txt',b'Test certificate')
            self.assertRedirects(self.client.post(reverse('editprofile'),data),reverse('profile'))
            self.provider.refresh_from_db()
            self.assertEqual(self.provider.experience,8)
            self.assertTrue(self.provider.image.storage.exists(self.provider.image.name))
            self.assertTrue(self.provider.cert.storage.exists(self.provider.cert.name))

    def test_invalid_profile_updates(self):
        self.client.force_login(self.provider_user)
        for field,value in [('username',''),('username','testcustomer'),('email','customer@example.com'),('email','bad'),('exp','-1'),('exp','abc'),('service','none')]:
            with self.subTest(field=field,value=value):
                data = self.data(); data[field]=value
                self.assertEqual(self.client.post(reverse('editprofile'),data).status_code,200)
                self.provider_user.refresh_from_db(); self.provider.refresh_from_db()
                self.assertEqual(self.provider_user.username,'testprovider')
                self.assertEqual(self.provider.experience,5)

    def test_unknown_service_rolls_back(self):
        self.client.force_login(self.provider_user)
        data=self.data(); data['service']=999999
        self.assertEqual(self.client.post(reverse('editprofile'),data).status_code,404)
        self.provider_user.refresh_from_db()
        self.assertEqual(self.provider_user.username,'testprovider')

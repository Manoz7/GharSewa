from tempfile import TemporaryDirectory
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse
from home.models import Service, Service_Man, Booking
from .base import BaseTestCase


class ServiceManagementTests(BaseTestCase):
    def setUp(self):
        self.client.force_login(self.admin)

    def test_create_service(self):
        self.assertEqual(self.client.get(reverse('add_service')).status_code,200)
        self.assertRedirects(self.client.post(reverse('add_service'),dict(service_name='Electrical',service_desc='Wiring')),reverse('allservices'))
        self.assertEqual(Service.objects.get(service_name='Electrical').service_desc,'Wiring')

    def test_duplicate_service(self):
        before=Service.objects.count()
        self.assertEqual(self.client.post(reverse('add_service'),dict(service_name='Plumbing',service_desc='Duplicate')).status_code,200)
        self.assertEqual(Service.objects.count(),before)

    def test_edit_service(self):
        url=reverse('editservices',args=[self.service.pk])
        self.assertEqual(self.client.get(url).status_code,200)
        self.assertEqual(self.client.post(url,dict(service_name='Updated',service_desc='New')).status_code,200)
        self.service.refresh_from_db()
        self.assertEqual(self.service.service_name,'Updated')
        self.assertEqual(self.service.service_desc,'New')

    def test_edit_service_upload(self):
        with TemporaryDirectory() as media, override_settings(MEDIA_ROOT=media):
            response=self.client.post(reverse('editservices',args=[self.service.pk]),dict(service_name='Plumbing',service_desc='New',image=SimpleUploadedFile('service.gif',bytes.fromhex('47494638396101000100800000000000ffffff21f90401000000002c00000000010001000002024401003b'),content_type='image/gif')))
            self.assertEqual(response.status_code,200)
            self.service.refresh_from_db()
            self.assertTrue(self.service.image.storage.exists(self.service.image.name))

    def test_delete_service_cascades(self):
        self.assertRedirects(self.client.post(reverse('deleteService',args=[self.service.pk])),reverse('allservices'))
        self.assertFalse(Service.objects.filter(pk=self.service.pk).exists())
        self.assertFalse(Service_Man.objects.filter(pk=self.provider.pk).exists())
        self.assertFalse(Booking.objects.filter(pk=self.booking.pk).exists())

    def test_customer_cannot_edit_or_add(self):
        self.client.force_login(self.customer_user)
        for url in [reverse('add_service'),reverse('editservices',args=[self.service.pk])]:
            self.assertRedirects(self.client.post(url,dict(service_name='Unauthorized',service_desc='No')),reverse('error'),target_status_code=403)
        self.service.refresh_from_db()
        self.assertEqual(self.service.service_name,'Plumbing')

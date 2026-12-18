from unittest.mock import patch
from django.contrib.auth.models import User
from django.db import IntegrityError
from django.urls import reverse
from home.models import Customer, Service_Man
from .base import BaseTestCase


class RegistrationTests(BaseTestCase):
    def payload(self, role):
        prefix = role + '_'
        data = {prefix+k: v for k,v in dict(username='newaccount', email='new@example.com', fname='New', lname='Person', pass1='Zebra!River4829', pass2='Zebra!River4829', phone='9800000003', address='Kathmandu').items()}
        if role == 'user':
            data.update(service=self.service.pk, city=self.city.pk, exp='3')
        return data

    def test_customer_registration(self):
        response = self.client.post(reverse('customer_register'), self.payload('customer'))
        self.assertRedirects(response, reverse('login'))
        user = User.objects.get(username='newaccount')
        self.assertTrue(user.check_password('Zebra!River4829'))
        self.assertEqual(Customer.objects.get(user=user).phone, '9800000003')

    def test_provider_registration(self):
        response = self.client.post(reverse('user_register'), self.payload('user'))
        self.assertRedirects(response, reverse('login'))
        provider = Service_Man.objects.get(user__username='newaccount')
        self.assertEqual(provider.status, self.pending)
        self.assertEqual(provider.service, self.service)
        self.assertEqual(provider.city, self.city)
        self.assertEqual(provider.experience, 3)

    def test_invalid_registration(self):
        for role in ('customer', 'user'):
            for field, value in [('username',''), ('username','TESTCUSTOMER'), ('email','customer@example.com'), ('email','invalid'), ('pass2','different'), ('fname','')]:
                with self.subTest(role=role, field=field, value=value):
                    data = self.payload(role)
                    data[role+'_'+field] = value
                    before = User.objects.count()
                    response = self.client.post(reverse(role+'_register'), data)
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(User.objects.count(), before)

    def test_invalid_provider_information(self):
        for field, value in [('service',999999), ('city',999999), ('exp','-1'), ('exp','abc'), ('service','none')]:
            with self.subTest(field=field,value=value):
                data = self.payload('user')
                data[field] = value
                response = self.client.post(reverse('user_register'), data)
                self.assertEqual(response.status_code, 200)
                self.assertFalse(User.objects.filter(username='newaccount').exists())

    def test_missing_pending_status(self):
        self.pending.delete()
        response = self.client.post(reverse('user_register'), self.payload('user'))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='newaccount').exists())

    def test_registration_rolls_back(self):
        for role, model in [('customer','Customer'), ('user','Service_Man')]:
            with self.subTest(role=role), patch('home.views.'+model+'.objects.create', side_effect=IntegrityError('simulated failure')):
                response = self.client.post(reverse(role+'_register'), self.payload(role))
                self.assertEqual(response.status_code, 200)
                self.assertFalse(User.objects.filter(username='newaccount').exists())

    def test_authenticated_registration_redirects(self):
        self.client.force_login(self.customer_user)
        for route in ('customer_register','user_register'):
            self.assertRedirects(self.client.get(reverse(route)), reverse('index'))

    def admin_payload(self):
        return dict(admin_username='newadmin', admin_email='newadmin@example.com', a_fname='New', a_lname='Admin', pw1='Zebra!River4829', pw2='Zebra!River4829')

    def test_admin_registration(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse('admin_register')).status_code, 200)
        self.assertRedirects(self.client.post(reverse('admin_register'), self.admin_payload()), reverse('dashboard'))
        self.assertTrue(User.objects.get(username='newadmin').is_superuser)

    def test_admin_invalid_registration(self):
        self.client.force_login(self.admin)
        for field,value in [('admin_username',''), ('admin_username','testadmin'), ('admin_email','admin@example.com'), ('admin_email','invalid'), ('pw2','different')]:
            with self.subTest(field=field,value=value):
                data = self.admin_payload(); data[field] = value
                before = User.objects.count()
                self.assertEqual(self.client.post(reverse('admin_register'),data).status_code,200)
                self.assertEqual(User.objects.count(),before)

    def test_admin_integrity_error(self):
        self.client.force_login(self.admin)
        with patch('home.views.User.objects.create_superuser', side_effect=IntegrityError('simulated failure')):
            self.assertEqual(self.client.post(reverse('admin_register'),self.admin_payload()).status_code,200)
        self.assertFalse(User.objects.filter(username='newadmin').exists())

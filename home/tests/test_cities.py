from django.urls import reverse
from home.models import City
from .base import BaseTestCase


class CityTests(BaseTestCase):
    def setUp(self):
        self.client.force_login(self.admin)

    def test_add_city(self):
        self.assertRedirects(self.client.post(reverse('city_list'),{'city':'Pokhara'}),reverse('city_list'))
        self.assertTrue(City.objects.filter(city='Pokhara').exists())

    def test_duplicate_city(self):
        self.assertRedirects(self.client.post(reverse('city_list'),{'city':self.city.city}),reverse('city_list'))
        self.assertEqual(City.objects.filter(city=self.city.city).count(),1)

    def test_delete_city(self):
        city=City.objects.create(city='Pokhara')
        self.assertRedirects(self.client.post(reverse('delete_city',args=[city.pk])),reverse('city_list'))
        self.assertFalse(City.objects.filter(pk=city.pk).exists())

    def test_customer_cannot_add_city(self):
        self.client.force_login(self.customer_user)
        self.assertRedirects(self.client.post(reverse('city_list'),{'city':'Pokhara'}),reverse('error'),target_status_code=403)
        self.assertFalse(City.objects.filter(city='Pokhara').exists())

from datetime import timedelta
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
from home.models import Booking, Customer, Service_Man, City, Status, Contact, BookUpdate
from home.admin import BookUpdateAdmin
from django.contrib import admin
from .base import BaseTestCase


class AdminRegressionTests(BaseTestCase):
    def setUp(self):
        self.client.force_login(self.admin)

    def test_marketplace_summary(self):
        response=self.client.get(reverse('admin_home'))
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.context['total_services'],1)
        self.assertEqual(response.context['total_users'],2)
        self.assertEqual(response.context['total_customers'],1)

    def test_legacy_summary(self):
        for params,count in [({},1),({'category':'users'},2),({'category':'customer'},1)]:
            with self.subTest(params=params):
                response=self.client.get(reverse('user_profile'),params)
                self.assertEqual(response.status_code,200)
                self.assertEqual(response.context['count'],count)
        self.assertEqual(self.client.get(reverse('user_profile'),{'category':'unknown'}).status_code,200)

    def test_edit_admin(self):
        url=reverse('edit_admin',args=[self.admin.pk])
        self.assertEqual(self.client.get(url).status_code,200)
        self.assertRedirects(self.client.post(url,dict(admin_username='updatedadmin',admin_email='updated@example.com',a_fname='Updated',a_lname='Admin')),reverse('admin_profile'))
        self.admin.refresh_from_db()
        self.assertEqual(self.admin.username,'updatedadmin')
        self.assertEqual(self.admin.email,'updated@example.com')

    def test_change_admin_password(self):
        url=reverse('changeadminpass',args=[self.admin.pk])
        self.assertEqual(self.client.get(url).status_code,200)
        response=self.client.post(url,dict(pw='AdminTest@2026',pw1='Zebra!River4829',pw2='Zebra!River4829'))
        self.assertRedirects(response,reverse('index'),fetch_redirect_response=False)
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.check_password('Zebra!River4829'))

    def test_invalid_admin_password_changes(self):
        url=reverse('changeadminpass',args=[self.admin.pk])
        for old,confirm in [('wrong','Zebra!River4829'),('AdminTest@2026','different')]:
            with self.subTest(old=old,confirm=confirm):
                response=self.client.post(url,dict(pw=old,pw1='Zebra!River4829',pw2=confirm))
                self.assertIn(response.status_code,(200,302))
                self.admin.refresh_from_db()
                self.assertTrue(self.admin.check_password('AdminTest@2026'))

    def test_delete_provider(self):
        self.assertRedirects(self.client.post(reverse('deleteUser',args=[self.provider.pk])),reverse('allusers'))
        self.assertFalse(User.objects.filter(pk=self.provider_user.pk).exists())
        self.assertFalse(Service_Man.objects.filter(pk=self.provider.pk).exists())
        self.assertFalse(Booking.objects.filter(pk=self.booking.pk).exists())

    def test_delete_customer(self):
        self.assertRedirects(self.client.post(reverse('deleteCustomer',args=[self.customer.pk])),reverse('allcustomers'))
        self.assertFalse(User.objects.filter(pk=self.customer_user.pk).exists())
        self.assertFalse(Customer.objects.filter(pk=self.customer.pk).exists())
        self.assertFalse(Booking.objects.filter(pk=self.booking.pk).exists())

    def test_delete_profiles_preserves_staff(self):
        for model,route in [(Customer,'deleteCustomer'),(Service_Man,'deleteUser')]:
            with self.subTest(route=route):
                profile=model.objects.create(user=self.admin)
                response=self.client.post(reverse(route,args=[profile.pk]))
                self.assertEqual(response.status_code,302)
                self.assertFalse(model.objects.filter(pk=profile.pk).exists())
                self.assertTrue(User.objects.filter(pk=self.admin.pk).exists())

    def test_repeat_approval(self):
        response=self.client.post(reverse('acceptUser',args=[self.provider.pk]))
        self.assertRedirects(response,reverse('allusers'))
        self.provider.refresh_from_db()
        self.assertEqual(self.provider.status,self.accepted)

    def test_missing_delete_targets(self):
        for route in ('deleteUser','deleteCustomer','deleteService','deleteFeedback','delete_city'):
            with self.subTest(route=route):
                self.assertEqual(self.client.post(reverse(route,args=[999999])).status_code,404)

    def test_customer_denied_admin_edit(self):
        self.client.force_login(self.customer_user)
        for route in ('edit_admin','changeadminpass'):
            self.assertRedirects(self.client.get(reverse(route,args=[self.admin.pk])),reverse('error'),target_status_code=403)


class WorkflowRegressionTests(BaseTestCase):
    def test_admin_login_paths(self):
        url=reverse('admin_login')
        self.assertEqual(self.client.get(url).status_code,200)
        self.assertRedirects(self.client.post(url,dict(logusername='testadmin',logpass='wrong')),url)
        self.client.force_login(self.admin)
        self.assertRedirects(self.client.get(url),reverse('dashboard'))
        self.client.force_login(self.customer_user)
        self.assertRedirects(self.client.get(url),reverse('error'),target_status_code=403)
        self.assertRedirects(self.client.get(reverse('login')),reverse('index'))

    def test_notification_permissions(self):
        url=reverse('notification')
        self.assertRedirects(self.client.get(url),reverse('admin_login'))
        self.client.force_login(self.customer_user)
        self.assertRedirects(self.client.get(url),reverse('error'),target_status_code=403)

    def test_booking_status_visible_to_participants_and_admin(self):
        for user in (self.customer_user,self.provider_user,self.admin):
            with self.subTest(user=user.username):
                self.client.force_login(user)
                response=self.client.get(reverse('booking_status',args=[self.booking.pk]))
                self.assertEqual(response.status_code,200)
                self.assertEqual(response.context['book'],self.booking)

    def test_invalid_booking_input(self):
        self.client.force_login(self.customer_user)
        url=reverse('booking',args=[self.provider_user.pk])
        for data in [dict(date='invalid',day='2',hour='2-4'),dict(date=(timezone.localdate()+timedelta(days=5)).isoformat(),day='',hour='2-4')]:
            with self.subTest(data=data):
                before=Booking.objects.count()
                self.assertEqual(self.client.post(url,data).status_code,200)
                self.assertEqual(Booking.objects.count(),before)

    def test_pending_provider_cannot_be_booked(self):
        self.client.force_login(self.customer_user)
        self.assertEqual(self.client.get(reverse('booking',args=[self.pending_user.pk])).status_code,404)

    def test_booking_role_redirects(self):
        self.client.force_login(self.provider_user)
        self.assertRedirects(self.client.get(reverse('booking',args=[self.provider_user.pk])),reverse('services'))
        self.assertRedirects(self.client.get(reverse('booking_details')),reverse('user_booking'))
        self.client.force_login(self.customer_user)
        self.assertRedirects(self.client.get(reverse('user_booking')),reverse('error'),target_status_code=403)
        self.client.force_login(self.admin)
        self.assertRedirects(self.client.get(reverse('booking_details')),reverse('error'),target_status_code=403)

    def test_unowned_and_finalized_bookings_cannot_change(self):
        self.client.force_login(self.pending_user)
        for route in ('accept_confirmation','spcancel_booking'):
            self.client.post(reverse(route,args=[self.booking.pk]))
            self.booking.refresh_from_db()
            self.assertEqual(self.booking.status,self.pending)
        self.client.force_login(self.provider_user)
        self.booking.status=self.accepted; self.booking.save()
        for route in ('accept_confirmation','spcancel_booking'):
            self.client.post(reverse(route,args=[self.booking.pk]))
            self.booking.refresh_from_db()
            self.assertEqual(self.booking.status,self.accepted)

    def test_search_edges(self):
        self.assertEqual(self.client.get(reverse('search_user')).status_code,200)
        response=self.client.get(reverse('search'),{'search':'x'*79})
        self.assertEqual(response.context['service'].count(),0)
        response=self.client.get(reverse('search'),{'search':'professional'})
        self.assertIn(self.service,response.context['service'])
        self.assertEqual(self.client.post(reverse('search_user'),{'city':999999,'service':self.service.pk}).status_code,404)


class ModelRegressionTests(BaseTestCase):
    def test_model_strings(self):
        self.assertEqual(str(self.city),'Kathmandu')
        city=City.objects.create(city='')
        self.assertEqual(str(city),f'City #{city.pk}')
        self.assertEqual(str(self.pending),'pending')
        self.assertEqual(str(Status.objects.create()),'Unknown status')
        self.assertEqual(str(self.provider),'testprovider')
        provider=Service_Man.objects.create()
        self.assertEqual(str(provider),f'Service Provider #{provider.pk}')
        self.assertEqual(str(Booking.objects.create()),'Unknown customer books Unknown provider')
        self.assertEqual(str(Contact(name='Visitor')),'Message from Visitor')

    def test_booking_update_descriptions(self):
        model_admin=BookUpdateAdmin(BookUpdate,admin.site)
        for text in ('short','x'*90):
            with self.subTest(text=text):
                update=BookUpdate.objects.create(book_id=self.booking.pk,update_desc=text)
                self.assertEqual(str(update),text[:30]+'...' if len(text)>30 else text)
                self.assertEqual(model_admin.short_description(update),text[:80]+'...' if len(text)>80 else text)

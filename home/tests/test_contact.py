from django.urls import reverse
from home.models import Contact
from .base import BaseTestCase


class ContactTests(BaseTestCase):
    def test_submit_contact(self):
        data=dict(name='Visitor',email='visitor@example.com',phone='123456789',content='Question')
        self.assertEqual(self.client.post(reverse('contact'),data).status_code,200)
        self.assertEqual(Contact.objects.get(email=data['email']).content,'Question')

    def test_empty_contact(self):
        self.assertEqual(self.client.post(reverse('contact'),dict(name='',email='visitor@example.com',phone='123',content='Question')).status_code,200)
        self.assertFalse(Contact.objects.exists())

    def test_feedback_delete(self):
        item=Contact.objects.create(name='Visitor',email='visitor@example.com',phone='123',content='Question')
        self.client.force_login(self.admin)
        self.assertIn(item,self.client.get(reverse('feedback')).context['msg'])
        self.assertRedirects(self.client.post(reverse('deleteFeedback',args=[item.pk])),reverse('feedback'))
        self.assertFalse(Contact.objects.filter(pk=item.pk).exists())

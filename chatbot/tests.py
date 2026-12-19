import json
import os
from unittest.mock import patch
from django.test import SimpleTestCase, Client, override_settings
from django.core.cache import cache
from .services import answer

class ServiceTests(SimpleTestCase):
    def test_english_faq(self):
        self.assertEqual(answer('How do I book a service?', 'en')[1], 'faq')
    def test_nepali_faq(self):
        self.assertEqual(answer('सेवा कसरी बुक गर्ने', 'ne')[1], 'faq')
    @patch.dict(os.environ, {'GEMINI_API_KEY':'','GEMINI_MODEL':''})
    def test_missing_key(self):
        self.assertEqual(answer('unknown question','en')[1], 'fallback')
    def test_private_data(self):
        self.assertEqual(answer('my email is test@example.com','en')[1], 'fallback')

@override_settings(ROOT_URLCONF='chatbot.urls', CACHES={'default':{'BACKEND':'django.core.cache.backends.locmem.LocMemCache'}})
class EndpointTests(SimpleTestCase):
    def setUp(self):
        cache.clear()
    def post(self, data):
        return self.client.post('/chat/', json.dumps(data), content_type='application/json')
    def test_faq(self):
        self.assertEqual(self.post({'message':'how to book'}).json()['source'],'faq')
    def test_invalid(self):
        for data in ({}, [], {'message':123}, {'message':'x'*501}, {'message':'hi','language':'fr'}):
            self.assertEqual(self.post(data).status_code,400)
    def test_method(self):
        self.assertEqual(self.client.get('/chat/').status_code,405)
    def test_csrf(self):
        self.assertEqual(Client(enforce_csrf_checks=True).post('/chat/', '{}', content_type='application/json').status_code,403)
    def test_rate_limit(self):
        for _ in range(10):
            self.assertEqual(self.post({'message':'how to book'}).status_code,200)
        self.assertEqual(self.post({'message':'how to book'}).status_code,429)

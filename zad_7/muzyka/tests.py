import json
from django.test import Client, TestCase
from django.urls import reverse
from .models import UtworMuzyczny


class DodawanieUtworuTests(TestCase):
    def setUp(self):
        self.client = Client(enforce_csrf_checks=True)
        self.client.get(reverse('index'))
        self.token = self.client.cookies['csrftoken'].value
        self.url = reverse('api_dodaj_utwor')
        self.data = {'wykonawca': 'Test', 'tytul': 'Album', 'gatunek': 'Rock',
                     'rok_wydania': '2024', 'ocena': '85', 'ulubiony': True}

    def post(self, data):
        return self.client.post(self.url, json.dumps(data), content_type='application/json', HTTP_X_CSRFTOKEN=self.token)

    def test_poprawne_dane(self):
        response = self.post(self.data)
        self.assertEqual(response.status_code, 201)
        self.assertTrue(UtworMuzyczny.objects.filter(pk=response.json()['id'], ocena=85, ulubiony=True).exists())
        self.assertEqual(self.client.get(reverse('api_utwory')).json()['items'][0]['tytul'], 'Album')
        self.assertIn('Test', self.client.get(reverse('api_autorzy')).json()['authors'])

    def test_brak_pola(self):
        del self.data['tytul']
        self.assertEqual(self.post(self.data).status_code, 400)
        self.assertFalse(UtworMuzyczny.objects.exists())

    def test_bledne_dane(self):
        for field, value in [('ocena', 101), ('ocena', 1.5), ('gatunek', 'x'*51), ('tytul', '  '), ('rok_wydania', 'abc')]:
            with self.subTest(field=field, value=value):
                self.assertEqual(self.post(dict(self.data, **{field: value})).status_code, 400)
        self.assertFalse(UtworMuzyczny.objects.exists())

    def test_bledny_json(self):
        response = self.client.post(self.url, '{', content_type='application/json', HTTP_X_CSRFTOKEN=self.token)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.post([]).status_code, 400)
        self.assertFalse(UtworMuzyczny.objects.exists())

    def test_csrf(self):
        for token in ['', 'x'*32]:
            response = self.client.post(self.url, json.dumps(self.data), content_type='application/json', HTTP_X_CSRFTOKEN=token)
            self.assertEqual(response.status_code, 403)
        self.assertFalse(UtworMuzyczny.objects.exists())

    def test_get_niedozwolony(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)

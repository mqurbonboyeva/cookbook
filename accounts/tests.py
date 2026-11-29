from django.test import TestCase
from django.urls import reverse

from .models import User


class AccountTests(TestCase):
    def test_register_creates_user_and_logs_in(self):
        resp = self.client.post(reverse('accounts:register'), {
            'first_name': 'Ali', 'last_name': 'Valiyev',
            'email': 'ali@example.com',
            'password1': 'Cook2026book', 'password2': 'Cook2026book',
        })
        self.assertRedirects(resp, reverse('home'))
        self.assertTrue(User.objects.filter(email='ali@example.com').exists())

    def test_duplicate_email_rejected(self):
        User.objects.create_user(email='ali@example.com', password='Cook2026book',
                                 first_name='A', last_name='B')
        resp = self.client.post(reverse('accounts:register'), {
            'first_name': 'Ali', 'last_name': 'V', 'email': 'ali@example.com',
            'password1': 'Cook2026book', 'password2': 'Cook2026book',
        })
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(User.objects.filter(email='ali@example.com').count(), 1)

    def test_login_required_redirects(self):
        resp = self.client.get(reverse('recipes:list'))
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse('accounts:login'), resp.url)
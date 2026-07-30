from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from core.models import ApplicationVersion
from employees.models import Employee

class CoreAppTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin_user = User.objects.create_superuser(
            username='admin',
            email='admin@fajid.local',
            password='Password123!'
        )
        self.version = ApplicationVersion.objects.create(
            version='1.0.0',
            release_name='Initial Release',
            is_current=True
        )

    def test_unauthenticated_user_redirects_to_login(self):
        response = self.client.get(reverse('dashboard:index'))
        self.assertRedirects(response, f"/login/?next=/dashboard/")

    def test_admin_login_success(self):
        response = self.client.post(reverse('accounts:login'), {
            'username': 'admin',
            'password': 'Password123!'
        })
        self.assertRedirects(response, reverse('dashboard:index'))

    def test_non_staff_user_login_rejection(self):
        User.objects.create_user(
            username='regular_emp',
            password='Password123!',
            is_staff=False,
            is_superuser=False
        )
        response = self.client.post(reverse('accounts:login'), {
            'username': 'regular_emp',
            'password': 'Password123!'
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Access Denied")

    def test_pwa_version_api(self):
        response = self.client.get(reverse('core:pwa_version'))
        self.assertEqual(response.status_code, 200)
        json_data = response.json()
        self.assertEqual(json_data['version'], '1.0.0')

    def test_offline_page(self):
        response = self.client.get(reverse('core:pwa_offline'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "You Are Currently Offline")

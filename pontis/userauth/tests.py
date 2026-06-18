from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User


class SignupTests(TestCase):

    def test_signup_success(self):
        response = self.client.post(reverse('signup'), {
            'username': 'newuser',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!'
        })

        # User should be created
        self.assertEqual(User.objects.count(), 1)

        # Should redirect after signup
        self.assertRedirects(response, reverse('home'))

    def test_signup_password_mismatch(self):
        response = self.client.post(reverse('signup'), {
            'username': 'newuser',
            'password1': 'pass12345',
            'password2': 'differentpass'
        })

        # No user created
        self.assertEqual(User.objects.count(), 0)

        # Should stay on page
        self.assertEqual(response.status_code, 200)

    def test_signup_weak_password(self):
        response = self.client.post(reverse('signup'), {
            'username': 'newuser',
            'password1': '123',
            'password2': '123'
        })

        self.assertEqual(User.objects.count(), 0)
        self.assertEqual(response.status_code, 200)

class LoginTests(TestCase):

    def setUp(self):
        # Create a test user
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )

    def test_login_success(self):
        response = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'testpass123'
        })

        # Should redirect after login
        self.assertRedirects(response, reverse('home'))

    def test_login_fail(self):
        response = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'wrongpassword'
        })

        # Should stay on page
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Invalid username or password")


class LogoutTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )

    def test_logout(self):
        # Log the user in first
        self.client.login(username='testuser', password='testpass123')

        # Now log out
        response = self.client.post(reverse('logout'))

        # Check redirect (adjust if needed)
        self.assertRedirects(response, reverse('login'))

        # Check user is logged out
        self.assertNotIn('_auth_user_id', self.client.session)
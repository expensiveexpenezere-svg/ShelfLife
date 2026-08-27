from django.test import TestCase
from django.test import Client
from django.urls import reverse
from django.contrib.auth.models import User


class LoginViewTests(TestCase):
    def test_home_shows_sign_in_gate_for_anonymous_users(self):
        response = self.client.get(reverse("home"))

        self.assertContains(response, "Sign in to continue")
        self.assertIn("no-store", response["Cache-Control"])

    def test_library_pages_redirect_anonymous_users_to_the_sign_in_gate(self):
        response = self.client.get(reverse("books"))

        self.assertRedirects(response, f"{reverse('home')}?next={reverse('books')}")

    def test_invalid_login_shows_error_message(self):
        response = self.client.post(
            reverse("login"),
            {"username": "doesnotexist", "password": "wrongpassword"},
            follow=True,
        )

        self.assertContains(response, "Invalid username or password")

    def test_valid_login_opens_the_home_page(self):
        User.objects.create_user(username="shelfuser", password="safe-password-123")

        response = self.client.post(
            reverse("login"),
            {"username": "shelfuser", "password": "safe-password-123", "next": "/"},
            follow=True,
        )

        self.assertContains(response, "Welcome to")
        self.assertNotContains(response, "Sign in to continue")

    def test_login_accepts_a_csrf_protected_post(self):
        User.objects.create_user(username="csrfuser", password="safe-password-123")
        client = Client(enforce_csrf_checks=True)
        client.get(reverse("home"))

        response = client.post(
            reverse("login"),
            {
                "username": "csrfuser",
                "password": "safe-password-123",
                "csrfmiddlewaretoken": client.cookies["csrftoken"].value,
            },
        )

        self.assertRedirects(response, reverse("home"), fetch_redirect_response=False)

    def test_stale_csrf_submission_returns_to_a_safe_page(self):
        client = Client(enforce_csrf_checks=True)
        response = client.post(reverse("login"), {"csrfmiddlewaretoken": "stale-token"})

        self.assertRedirects(response, reverse("home"), fetch_redirect_response=False)

    def test_logout_returns_to_the_sign_in_gate(self):
        user = User.objects.create_user(username="logoutuser", password="safe-password-123")
        self.client.force_login(user)

        response = self.client.post(reverse("logout"), follow=True)

        self.assertContains(response, "Sign in to continue")

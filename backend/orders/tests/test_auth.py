"""Automated tests for JWT login, refresh, and /api/auth/me/."""

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .helpers import create_sample_setup


class AuthenticationTests(APITestCase):
    def setUp(self):
        self.setup = create_sample_setup()
        self.login_url = reverse("auth-login")
        self.refresh_url = reverse("auth-refresh")
        self.me_url = reverse("auth-me")

    def test_login_issues_jwt_and_me_returns_profile(self):
        res = self.client.post(
            self.login_url,
            {"username": "heb_test", "password": "TestPassword!123"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("access", res.data)
        self.assertIn("refresh", res.data)
        self.assertEqual(res.data["user"]["role"], "OFFICE")
        self.assertEqual(res.data["user"]["office_name"], "Hebbal Software Office")

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {res.data['access']}")
        me_res = self.client.get(self.me_url)
        self.assertEqual(me_res.status_code, status.HTTP_200_OK)
        self.assertEqual(me_res.data["username"], "heb_test")

    def test_invalid_credentials_rejected(self):
        res = self.client.post(
            self.login_url,
            {"username": "heb_test", "password": "wrong-password"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_refresh_token_flow(self):
        login_res = self.client.post(
            self.login_url,
            {"username": "owner_test", "password": "TestPassword!123"},
            format="json",
        )
        refresh_res = self.client.post(
            self.refresh_url,
            {"refresh": login_res.data["refresh"]},
            format="json",
        )
        self.assertEqual(refresh_res.status_code, status.HTTP_200_OK)
        self.assertIn("access", refresh_res.data)

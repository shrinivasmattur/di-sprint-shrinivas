"""Automated tests for authentication and role-based access control."""

from unittest.mock import patch

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .helpers import create_sample_setup, ist_datetime


class PermissionsTests(APITestCase):
    def setUp(self):
        self.setup = create_sample_setup()
        self.office_url = reverse("office-orders")
        self.kitchen_url = reverse("kitchen-dashboard")
        self.owner_orders_url = reverse("owner-orders")
        self.owner_offices_url = reverse("owner-office-list")

    def test_unauthenticated_requests_denied(self):
        self.assertEqual(self.client.get(self.office_url).status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(self.client.get(self.kitchen_url).status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(self.client.get(self.owner_orders_url).status_code, status.HTTP_401_UNAUTHORIZED)

    def test_office_user_cannot_access_kitchen_or_owner_endpoints(self):
        self.client.force_authenticate(user=self.setup["users"]["hebbal"])
        self.assertEqual(self.client.get(self.kitchen_url).status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.get(self.owner_orders_url).status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.get(self.owner_offices_url).status_code, status.HTTP_403_FORBIDDEN)

    def test_kitchen_user_scoped_to_own_kitchen_and_blocked_from_owner(self):
        self.client.force_authenticate(user=self.setup["users"]["kitchen1"])
        # Allowed on own kitchen
        self.assertEqual(self.client.get(self.kitchen_url).status_code, status.HTTP_200_OK)
        # Blocked from viewing Kitchen 2
        other_kitchen_res = self.client.get(f"{self.kitchen_url}?kitchen_id={self.setup['k2'].id}")
        self.assertEqual(other_kitchen_res.status_code, status.HTTP_403_FORBIDDEN)
        # Blocked from owner endpoints and office order submission
        self.assertEqual(self.client.get(self.owner_orders_url).status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.post(self.office_url, {}, format="json").status_code, status.HTTP_403_FORBIDDEN)

    def test_office_only_sees_its_own_orders(self):
        self.client.force_authenticate(user=self.setup["users"]["hebbal"])
        with patch("django.utils.timezone.now", return_value=ist_datetime(2027, 6, 15, 9, 0, 0)):
            self.client.post(
                self.office_url,
                {"delivery_date": "2027-06-15", "veg_quantity": 40, "non_veg_quantity": 20},
                format="json",
            )

        self.client.force_authenticate(user=self.setup["users"]["hospital"])
        res = self.client.get(self.office_url)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res.data), 0)

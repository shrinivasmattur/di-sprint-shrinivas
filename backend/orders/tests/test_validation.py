"""Automated tests for invalid quantities and past delivery dates."""

from unittest.mock import patch

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .helpers import create_sample_setup, ist_datetime


class OrderValidationTests(APITestCase):
    def setUp(self):
        self.setup = create_sample_setup()
        self.url = reverse("office-orders")
        self.client.force_authenticate(user=self.setup["users"]["hebbal"])

    def test_negative_quantities_rejected(self):
        with patch("django.utils.timezone.now", return_value=ist_datetime(2027, 6, 15, 8, 30, 0)):
            res = self.client.post(
                self.url,
                {"delivery_date": "2027-06-15", "veg_quantity": -5, "non_veg_quantity": 10},
                format="json",
            )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_zero_total_boxes_rejected(self):
        with patch("django.utils.timezone.now", return_value=ist_datetime(2027, 6, 15, 8, 30, 0)):
            res = self.client.post(
                self.url,
                {"delivery_date": "2027-06-15", "veg_quantity": 0, "non_veg_quantity": 0},
                format="json",
            )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_jain_only_order_is_valid(self):
        with patch("django.utils.timezone.now", return_value=ist_datetime(2027, 6, 15, 8, 30, 0)):
            res = self.client.post(
                self.url,
                {
                    "delivery_date": "2027-06-15",
                    "veg_quantity": 0,
                    "non_veg_quantity": 0,
                    "jain_quantity": 4,
                },
                format="json",
            )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data["jain_quantity"], 4)
        self.assertEqual(res.data["total_boxes"], 4)

    def test_negative_jain_quantity_rejected(self):
        with patch("django.utils.timezone.now", return_value=ist_datetime(2027, 6, 15, 8, 30, 0)):
            res = self.client.post(
                self.url,
                {
                    "delivery_date": "2027-06-15",
                    "veg_quantity": 0,
                    "non_veg_quantity": 0,
                    "jain_quantity": -1,
                },
                format="json",
            )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_non_integer_quantity_rejected(self):
        with patch("django.utils.timezone.now", return_value=ist_datetime(2027, 6, 15, 8, 30, 0)):
            res = self.client.post(
                self.url,
                {"delivery_date": "2027-06-15", "veg_quantity": "twenty", "non_veg_quantity": 5},
                format="json",
            )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_past_delivery_date_rejected(self):
        with patch("django.utils.timezone.now", return_value=ist_datetime(2027, 6, 15, 8, 30, 0)):
            res = self.client.post(
                self.url,
                {"delivery_date": "2027-06-14", "veg_quantity": 10, "non_veg_quantity": 5},
                format="json",
            )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

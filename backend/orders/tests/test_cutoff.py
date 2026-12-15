"""Automated tests for the 10:00 AM Asia/Kolkata order cutoff rule."""

from datetime import date
from unittest.mock import patch

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from orders.models import Order
from .helpers import create_sample_setup, ist_datetime


class OrderCutoffTests(APITestCase):
    def setUp(self):
        self.setup = create_sample_setup()
        self.url = reverse("office-orders")
        self.target_date = date(2027, 6, 15)

    def test_order_accepted_before_10_am_ist(self):
        """Orders submitted at 09:12 AM and 09:59:59 AM IST for today are accepted."""
        self.client.force_authenticate(user=self.setup["users"]["hebbal"])
        with patch("django.utils.timezone.now", return_value=ist_datetime(2027, 6, 15, 9, 12, 0)):
            res = self.client.post(
                self.url,
                {"delivery_date": "2027-06-15", "veg_quantity": 40, "non_veg_quantity": 20},
                format="json",
            )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data["status"], Order.Status.ACCEPTED)
        self.assertEqual(res.data["veg_quantity"], 40)
        self.assertEqual(res.data["non_veg_quantity"], 20)
        self.assertEqual(res.data["jain_quantity"], 0)

        self.client.force_authenticate(user=self.setup["users"]["saraswathipuram"])
        with patch("django.utils.timezone.now", return_value=ist_datetime(2027, 6, 15, 9, 59, 59)):
            res_edge = self.client.post(
                self.url,
                {"delivery_date": "2027-06-15", "veg_quantity": 15, "non_veg_quantity": 0},
                format="json",
            )
        self.assertEqual(res_edge.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res_edge.data["status"], Order.Status.ACCEPTED)

    def test_order_rejected_exactly_at_10_am_ist(self):
        """Orders submitted at exactly 10:00:00 AM IST for today must be rejected."""
        self.client.force_authenticate(user=self.setup["users"]["law_college"])
        with patch("django.utils.timezone.now", return_value=ist_datetime(2027, 6, 15, 10, 0, 0)):
            res = self.client.post(
                self.url,
                {"delivery_date": "2027-06-15", "veg_quantity": 0, "non_veg_quantity": 10},
                format="json",
            )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(res.data["order"]["status"], Order.Status.REJECTED)
        self.assertEqual(Order.objects.filter(status=Order.Status.REJECTED).count(), 1)

    def test_order_rejected_after_10_am_ist_ignoring_client_spoofing(self):
        """Law College order at 10:04 AM IST is rejected even if client passes spoofed fields."""
        self.client.force_authenticate(user=self.setup["users"]["law_college"])
        with patch("django.utils.timezone.now", return_value=ist_datetime(2027, 6, 15, 10, 4, 0)):
            res = self.client.post(
                self.url,
                {
                    "delivery_date": "2027-06-15",
                    "veg_quantity": 0,
                    "non_veg_quantity": 10,
                    # Attempted client-side bypass fields:
                    "submitted_at": "2027-06-15T09:00:00+05:30",
                    "status": "ACCEPTED",
                },
                format="json",
            )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(res.data["order"]["status"], Order.Status.REJECTED)
        saved_order = Order.objects.get(pk=res.data["order"]["id"])
        self.assertEqual(saved_order.status, Order.Status.REJECTED)

    def test_future_date_order_accepted_after_10_am_ist(self):
        """Orders for tomorrow or future dates remain accepted even after 10:00 AM IST."""
        self.client.force_authenticate(user=self.setup["users"]["law_college"])
        with patch("django.utils.timezone.now", return_value=ist_datetime(2027, 6, 15, 14, 30, 0)):
            res = self.client.post(
                self.url,
                {"delivery_date": "2027-06-16", "veg_quantity": 5, "non_veg_quantity": 10},
                format="json",
            )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data["status"], Order.Status.ACCEPTED)

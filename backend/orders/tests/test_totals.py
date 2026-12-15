"""Automated tests verifying Veg, Non-Veg, and Kitchen-wise totals."""

from decimal import Decimal
from unittest.mock import patch

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .helpers import create_sample_setup, ist_datetime


class KitchenTotalsTests(APITestCase):
    def setUp(self):
        self.setup = create_sample_setup()
        self.submit_url = reverse("office-orders")
        self.kitchen_url = reverse("kitchen-dashboard")
        self.owner_totals_url = reverse("owner-kitchen-totals")

    def _place_sample_orders(self):
        # 1. Hospital Admin: 30 veg at 8:40 AM -> K1 (Accepted)
        self.client.force_authenticate(user=self.setup["users"]["hospital"])
        with patch("django.utils.timezone.now", return_value=ist_datetime(2027, 6, 15, 8, 40, 0)):
            self.client.post(
                self.submit_url,
                {"delivery_date": "2027-06-15", "veg_quantity": 30, "non_veg_quantity": 0},
                format="json",
            )

        # 2. Hebbal Software Office: 40 veg, 20 non-veg at 9:12 AM -> K2 (Accepted)
        self.client.force_authenticate(user=self.setup["users"]["hebbal"])
        with patch("django.utils.timezone.now", return_value=ist_datetime(2027, 6, 15, 9, 12, 0)):
            self.client.post(
                self.submit_url,
                {"delivery_date": "2027-06-15", "veg_quantity": 40, "non_veg_quantity": 20},
                format="json",
            )

        # 3. Saraswathipuram Bank Branch: 15 veg at 9:58 AM -> K1 (Accepted)
        self.client.force_authenticate(user=self.setup["users"]["saraswathipuram"])
        with patch("django.utils.timezone.now", return_value=ist_datetime(2027, 6, 15, 9, 58, 0)):
            self.client.post(
                self.submit_url,
                {"delivery_date": "2027-06-15", "veg_quantity": 15, "non_veg_quantity": 0},
                format="json",
            )

        # 4. Law College Office: 10 non-veg at 10:04 AM -> K1 (Rejected as late)
        self.client.force_authenticate(user=self.setup["users"]["law_college"])
        with patch("django.utils.timezone.now", return_value=ist_datetime(2027, 6, 15, 10, 4, 0)):
            self.client.post(
                self.submit_url,
                {"delivery_date": "2027-06-15", "veg_quantity": 0, "non_veg_quantity": 10},
                format="json",
            )

    def test_veg_non_veg_and_kitchen_wise_totals(self):
        """Kitchen dashboards & owner totals reflect only accepted orders per kitchen."""
        self._place_sample_orders()

        # Kitchen 1 dashboard (Hospital 30 veg + Saraswathipuram 15 veg; Law College 10 non-veg rejected)
        self.client.force_authenticate(user=self.setup["users"]["kitchen1"])
        k1_res = self.client.get(f"{self.kitchen_url}?date=2027-06-15")
        self.assertEqual(k1_res.status_code, status.HTTP_200_OK)
        self.assertEqual(k1_res.data["summary"]["total_veg"], 45)
        self.assertEqual(k1_res.data["summary"]["total_non_veg"], 0)
        self.assertEqual(k1_res.data["summary"]["total_boxes"], 45)
        self.assertEqual(k1_res.data["summary"]["accepted_orders_count"], 2)
        self.assertEqual(k1_res.data["summary"]["rejected_orders_count"], 1)

        # Kitchen 2 dashboard (Hebbal 40 veg + 20 non-veg)
        self.client.force_authenticate(user=self.setup["users"]["kitchen2"])
        k2_res = self.client.get(f"{self.kitchen_url}?date=2027-06-15")
        self.assertEqual(k2_res.status_code, status.HTTP_200_OK)
        self.assertEqual(k2_res.data["summary"]["total_veg"], 40)
        self.assertEqual(k2_res.data["summary"]["total_non_veg"], 20)
        self.assertEqual(k2_res.data["summary"]["total_boxes"], 60)
        self.assertEqual(k2_res.data["summary"]["accepted_orders_count"], 1)

        # Owner combined daily kitchen totals (Total Veg = 85, Total Non-Veg = 20)
        self.client.force_authenticate(user=self.setup["users"]["owner"])
        owner_res = self.client.get(f"{self.owner_totals_url}?date=2027-06-15")
        self.assertEqual(owner_res.status_code, status.HTTP_200_OK)
        kitchens = {k["kitchen_code"]: k for k in owner_res.data["kitchens"]}
        self.assertEqual(kitchens["K1"]["total_veg"], 45)
        self.assertEqual(kitchens["K1"]["total_non_veg"], 0)
        self.assertEqual(kitchens["K2"]["total_veg"], 40)
        self.assertEqual(kitchens["K2"]["total_non_veg"], 20)
        total_veg = sum(k["total_veg"] for k in kitchens.values())
        total_non_veg = sum(k["total_non_veg"] for k in kitchens.values())
        self.assertEqual(total_veg, 85)
        self.assertEqual(total_non_veg, 20)

    def test_reassigning_office_routes_new_orders_to_new_kitchen(self):
        """Reassigning Saraswathipuram to K2 updates future order routing without altering old orders."""
        self._place_sample_orders()

        self.client.force_authenticate(user=self.setup["users"]["owner"])
        office_id = self.setup["offices"]["saraswathipuram"].id
        patch_res = self.client.patch(
            reverse("owner-office-detail", args=[office_id]),
            {"assigned_kitchen": self.setup["k2"].id},
            format="json",
        )
        self.assertEqual(patch_res.status_code, status.HTTP_200_OK)

        # New order for next day goes to K2
        self.client.force_authenticate(user=self.setup["users"]["saraswathipuram"])
        with patch("django.utils.timezone.now", return_value=ist_datetime(2027, 6, 16, 8, 30, 0)):
            order_res = self.client.post(
                self.submit_url,
                {"delivery_date": "2027-06-16", "veg_quantity": 25, "non_veg_quantity": 5},
                format="json",
            )
        self.assertEqual(order_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(order_res.data["kitchen_code"], "K2")

    def test_kitchen_dashboard_estimates_value_from_accepted_orders_and_configured_prices(self):
        self._place_sample_orders()
        kitchen1 = self.setup["k1"]
        kitchen1.veg_price_per_box = Decimal("80.00")
        kitchen1.non_veg_price_per_box = Decimal("120.00")
        kitchen1.save()

        kitchen2 = self.setup["k2"]
        kitchen2.veg_price_per_box = Decimal("80.00")
        kitchen2.non_veg_price_per_box = Decimal("120.00")
        kitchen2.save()

        self.client.force_authenticate(user=self.setup["users"]["kitchen1"])
        kitchen1_response = self.client.get(f"{self.kitchen_url}?date=2027-06-15")

        self.assertEqual(kitchen1_response.status_code, status.HTTP_200_OK)
        self.assertEqual(kitchen1_response.data["kitchen"]["estimated_order_value"], "3600.00")

        self.client.force_authenticate(user=self.setup["users"]["kitchen2"])
        kitchen2_response = self.client.get(f"{self.kitchen_url}?date=2027-06-15")

        self.assertEqual(kitchen2_response.status_code, status.HTTP_200_OK)
        self.assertEqual(kitchen2_response.data["kitchen"]["estimated_order_value"], "5600.00")

    def test_kitchen_dashboard_value_is_unavailable_until_both_prices_are_configured(self):
        self.client.force_authenticate(user=self.setup["users"]["kitchen1"])

        response = self.client.get(f"{self.kitchen_url}?date=2027-06-15")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsNone(response.data["kitchen"]["estimated_order_value"])

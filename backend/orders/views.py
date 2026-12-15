"""REST API views for Office ordering, Kitchen dashboards, and Owner reporting."""

from datetime import date

from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import User
from accounts.permissions import IsKitchenOrOwner, IsOfficeUser, IsOwner
from operations.models import Kitchen
from .models import Order
from .serializers import OrderCreateSerializer, OrderSerializer
from .services import (
    get_cutoff_status,
    get_ist_now,
    get_kitchen_dashboard_data,
    get_owner_analytics,
    get_owner_kitchen_totals,
    submit_office_order,
)


def _parse_date_param(raw_date: str | None) -> date:
    """Parse YYYY-MM-DD query param, defaulting to today in Asia/Kolkata."""
    if not raw_date:
        return get_ist_now().date()
    try:
        return date.fromisoformat(raw_date)
    except ValueError as exc:
        raise ValidationError({"date": "Invalid date format. Use YYYY-MM-DD."}) from exc


class CutoffStatusView(APIView):
    """Informational endpoint exposing current server IST time and 10:00 AM cutoff state."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(get_cutoff_status(), status=status.HTTP_200_OK)


class OfficeOrderListCreateView(APIView):
    """Office portal endpoint to view previous orders or submit a new lunch order."""

    permission_classes = [IsOfficeUser]

    def get(self, request):
        orders = (
            Order.objects.filter(office=request.user.office)
            .select_related("office", "kitchen", "submitted_by")
            .prefetch_related("items")
        )
        return Response(OrderSerializer(orders, many=True).data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = OrderCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        order, accepted = submit_office_order(
            user=request.user,
            delivery_date=serializer.validated_data["delivery_date"],
            veg_quantity=serializer.validated_data["veg_quantity"],
            non_veg_quantity=serializer.validated_data["non_veg_quantity"],
            jain_quantity=serializer.validated_data["jain_quantity"],
        )
        payload = OrderSerializer(order).data

        if not accepted:
            return Response(
                {
                    "detail": order.rejection_reason,
                    "order": payload,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(payload, status=status.HTTP_201_CREATED)


class KitchenDashboardView(APIView):
    """Kitchen dashboard showing daily Veg, Non-Veg, Total boxes, and office-wise counts."""

    permission_classes = [IsKitchenOrOwner]

    def get(self, request):
        target_date = _parse_date_param(request.query_params.get("date"))
        requested_kitchen_id = request.query_params.get("kitchen_id")

        if request.user.role == User.Role.KITCHEN:
            # Kitchen staff can only inspect their own assigned kitchen.
            if requested_kitchen_id and str(request.user.kitchen_id) != str(requested_kitchen_id):
                raise PermissionDenied("You can only view the dashboard for your assigned kitchen.")
            kitchen = request.user.kitchen
        else:
            if requested_kitchen_id:
                kitchen = get_object_or_404(Kitchen, pk=requested_kitchen_id)
            else:
                kitchen = Kitchen.objects.filter(is_active=True).order_by("code").first()
                if kitchen is None:
                    raise ValidationError({"kitchen": "No active kitchens configured."})

        data = get_kitchen_dashboard_data(kitchen, target_date)
        return Response(data, status=status.HTTP_200_OK)


class OwnerOrderListView(generics.ListAPIView):
    """Owner view of all office orders (both accepted and rejected), with filters."""

    permission_classes = [IsOwner]
    serializer_class = OrderSerializer

    def get_queryset(self):
        queryset = (
            Order.objects.select_related("office", "kitchen", "submitted_by")
            .prefetch_related("items")
            .all()
        )
        date_param = self.request.query_params.get("date")
        status_param = self.request.query_params.get("status")
        kitchen_id = self.request.query_params.get("kitchen_id")
        office_id = self.request.query_params.get("office_id")

        if date_param:
            queryset = queryset.filter(delivery_date=_parse_date_param(date_param))
        if status_param in {Order.Status.ACCEPTED, Order.Status.REJECTED}:
            queryset = queryset.filter(status=status_param)
        if kitchen_id:
            queryset = queryset.filter(kitchen_id=kitchen_id)
        if office_id:
            queryset = queryset.filter(office_id=office_id)

        return queryset


class OwnerKitchenTotalsView(APIView):
    """Owner endpoint returning daily box totals broken down by kitchen."""

    permission_classes = [IsOwner]

    def get(self, request):
        target_date = _parse_date_param(request.query_params.get("date"))
        totals = get_owner_kitchen_totals(target_date)
        return Response(
            {
                "date": target_date.isoformat(),
                "kitchens": totals,
            },
            status=status.HTTP_200_OK,
        )


class OwnerAnalyticsView(APIView):
    """Owner endpoint returning historical daily trends and summary KPIs."""

    permission_classes = [IsOwner]

    def get(self, request):
        raw_days = request.query_params.get("days", "14")
        try:
            days = int(raw_days)
        except ValueError as exc:
            raise ValidationError({"days": "days must be an integer."}) from exc

        return Response(get_owner_analytics(days=days), status=status.HTTP_200_OK)

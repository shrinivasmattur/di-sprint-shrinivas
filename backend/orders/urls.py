"""URL routing for order submission, kitchen dashboards, and owner analytics."""

from django.urls import path

from .views import (
    CutoffStatusView,
    KitchenDashboardView,
    OfficeOrderListCreateView,
    OwnerAnalyticsView,
    OwnerKitchenTotalsView,
    OwnerOrderListView,
)

urlpatterns = [
    path("orders/cutoff-status/", CutoffStatusView.as_view(), name="orders-cutoff-status"),
    path("office/orders/", OfficeOrderListCreateView.as_view(), name="office-orders"),
    path("kitchen/dashboard/", KitchenDashboardView.as_view(), name="kitchen-dashboard"),
    path("owner/orders/", OwnerOrderListView.as_view(), name="owner-orders"),
    path("owner/kitchen-totals/", OwnerKitchenTotalsView.as_view(), name="owner-kitchen-totals"),
    path("owner/analytics/", OwnerAnalyticsView.as_view(), name="owner-analytics"),
]

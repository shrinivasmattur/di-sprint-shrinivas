"""URL routing for operations (Owner kitchen & office management)."""

from django.urls import path

from .views import (
    OwnerKitchenListView,
    OwnerOfficeDetailView,
    OwnerOfficeListCreateView,
)

urlpatterns = [
    path("owner/kitchens/", OwnerKitchenListView.as_view(), name="owner-kitchen-list"),
    path("owner/offices/", OwnerOfficeListCreateView.as_view(), name="owner-office-list"),
    path("owner/offices/<int:pk>/", OwnerOfficeDetailView.as_view(), name="owner-office-detail"),
]

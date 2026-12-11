"""Owner views for managing Kitchens and Office-to-Kitchen assignments."""

from rest_framework import generics

from accounts.permissions import IsOwner
from .models import Kitchen, Office
from .serializers import KitchenSerializer, OfficeSerializer


class OwnerKitchenListView(generics.ListAPIView):
    """List all kitchens (available to Owner for overview and office assignment)."""

    permission_classes = [IsOwner]
    serializer_class = KitchenSerializer
    queryset = Kitchen.objects.all().prefetch_related("offices")


class OwnerOfficeListCreateView(generics.ListCreateAPIView):
    """List all offices or register a new office and assign it to a kitchen."""

    permission_classes = [IsOwner]
    serializer_class = OfficeSerializer
    queryset = Office.objects.select_related("assigned_kitchen").all()


class OwnerOfficeDetailView(generics.RetrieveUpdateAPIView):
    """Retrieve, update, or reassign an office to another kitchen."""

    permission_classes = [IsOwner]
    serializer_class = OfficeSerializer
    queryset = Office.objects.select_related("assigned_kitchen").all()

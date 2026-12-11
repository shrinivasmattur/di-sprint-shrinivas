"""Serializers for Kitchens and Offices."""

from rest_framework import serializers

from .models import Kitchen, Office


class KitchenSerializer(serializers.ModelSerializer):
    """Read serializer for kitchens including active office counts."""

    assigned_office_count = serializers.SerializerMethodField()

    class Meta:
        model = Kitchen
        fields = [
            "id",
            "name",
            "code",
            "location",
            "daily_capacity",
            "is_active",
            "assigned_office_count",
            "created_at",
            "updated_at",
        ]

    def get_assigned_office_count(self, obj: Kitchen) -> int:
        return obj.offices.filter(is_active=True).count()


class OfficeSerializer(serializers.ModelSerializer):
    """Serializer for listing, creating, and reassigning offices."""

    assigned_kitchen_name = serializers.CharField(source="assigned_kitchen.name", read_only=True)
    assigned_kitchen_code = serializers.CharField(source="assigned_kitchen.code", read_only=True)

    class Meta:
        model = Office
        fields = [
            "id",
            "name",
            "code",
            "address_area",
            "contact_person",
            "contact_phone",
            "assigned_kitchen",
            "assigned_kitchen_name",
            "assigned_kitchen_code",
            "is_active",
            "created_at",
            "updated_at",
        ]

    def validate_assigned_kitchen(self, kitchen: Kitchen) -> Kitchen:
        if not kitchen.is_active:
            raise serializers.ValidationError("Cannot assign an office to an inactive kitchen.")
        return kitchen

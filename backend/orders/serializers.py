"""Serializers for creating and reading lunch Orders."""

from rest_framework import serializers

from .models import Order
from .services import IST


class OrderCreateSerializer(serializers.Serializer):
    """Validates incoming office order quantities and delivery date."""

    delivery_date = serializers.DateField()
    veg_quantity = serializers.IntegerField(min_value=0, max_value=5000)
    non_veg_quantity = serializers.IntegerField(min_value=0, max_value=5000)
    jain_quantity = serializers.IntegerField(min_value=0, max_value=5000, required=False, default=0)

    def validate(self, attrs):
        if attrs["veg_quantity"] + attrs["non_veg_quantity"] + attrs["jain_quantity"] <= 0:
            raise serializers.ValidationError(
                "At least one lunch box (veg, non-veg, or Jain) must be ordered."
            )
        return attrs


class OrderSerializer(serializers.ModelSerializer):
    """Read serializer exposing order details, meal quantities, and IST timestamp."""

    office_name = serializers.CharField(source="office.name", read_only=True)
    office_code = serializers.CharField(source="office.code", read_only=True)
    kitchen_name = serializers.CharField(source="kitchen.name", read_only=True)
    kitchen_code = serializers.CharField(source="kitchen.code", read_only=True)
    submitted_by_username = serializers.CharField(source="submitted_by.username", read_only=True)
    submitted_at_ist = serializers.SerializerMethodField()
    veg_quantity = serializers.IntegerField(read_only=True)
    non_veg_quantity = serializers.IntegerField(read_only=True)
    jain_quantity = serializers.IntegerField(read_only=True)
    total_boxes = serializers.IntegerField(read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "office",
            "office_name",
            "office_code",
            "kitchen",
            "kitchen_name",
            "kitchen_code",
            "submitted_by_username",
            "delivery_date",
            "status",
            "rejection_reason",
            "veg_quantity",
            "non_veg_quantity",
            "jain_quantity",
            "total_boxes",
            "submitted_at",
            "submitted_at_ist",
            "created_at",
        ]

    def get_submitted_at_ist(self, obj: Order) -> str:
        return obj.submitted_at.astimezone(IST).isoformat()

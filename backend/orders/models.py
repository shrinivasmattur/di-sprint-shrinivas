"""Database models for lunch box Orders and meal-type OrderItems."""

from django.conf import settings
from django.db import models
from django.utils import timezone

from operations.models import Kitchen, Office


class Order(models.Model):
    """Represents a daily lunch order submitted by an office (accepted or rejected)."""

    class Status(models.TextChoices):
        ACCEPTED = "ACCEPTED", "Accepted"
        REJECTED = "REJECTED", "Rejected (Late)"

    office = models.ForeignKey(
        Office,
        on_delete=models.PROTECT,
        related_name="orders",
    )
    # Snapshot the kitchen assigned to the office when this order was placed so
    # historical kitchen counts remain accurate if the office is reassigned later.
    kitchen = models.ForeignKey(
        Kitchen,
        on_delete=models.PROTECT,
        related_name="orders",
    )
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="submitted_orders",
    )
    delivery_date = models.DateField(db_index=True)
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        db_index=True,
    )
    rejection_reason = models.CharField(max_length=255, blank=True, default="")
    submitted_at = models.DateTimeField(default=timezone.now, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "orders"
        ordering = ["-delivery_date", "-submitted_at"]
        indexes = [
            models.Index(fields=["delivery_date", "status"]),
            models.Index(fields=["kitchen", "delivery_date", "status"]),
        ]

    def _item_qty(self, meal_type: str) -> int:
        for item in self.items.all():
            if item.meal_type == meal_type:
                return item.quantity
        return 0

    @property
    def veg_quantity(self) -> int:
        return self._item_qty(OrderItem.MealType.VEG)

    @property
    def non_veg_quantity(self) -> int:
        return self._item_qty(OrderItem.MealType.NON_VEG)

    @property
    def jain_quantity(self) -> int:
        return self._item_qty(OrderItem.MealType.JAIN)

    @property
    def total_boxes(self) -> int:
        return self.veg_quantity + self.non_veg_quantity + self.jain_quantity

    def __str__(self) -> str:
        return f"Order #{self.pk} - {self.office.name} ({self.delivery_date}) [{self.status}]"


class OrderItem(models.Model):
    """Line item specifying a meal type and box count for an Order."""

    class MealType(models.TextChoices):
        VEG = "VEG", "Vegetarian"
        NON_VEG = "NON_VEG", "Non-Vegetarian"
        JAIN = "JAIN", "Jain"

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
    )
    meal_type = models.CharField(max_length=16, choices=MealType.choices)
    quantity = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "order_items"
        constraints = [
            models.UniqueConstraint(
                fields=["order", "meal_type"],
                name="unique_order_meal_type",
            ),
            models.CheckConstraint(
                condition=models.Q(quantity__gte=0),
                name="order_item_quantity_non_negative",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.meal_type}: {self.quantity} (Order #{self.order_id})"

"""Models for Kitchens and corporate Offices served by Annapoorna Tiffin Centre."""

from django.core.validators import MinValueValidator
from django.db import models


class Kitchen(models.Model):
    """Represents one of Annapoorna's preparation kitchens (e.g., Kitchen 1, Kitchen 2)."""

    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=20, unique=True)
    location = models.CharField(max_length=150)
    daily_capacity = models.PositiveIntegerField(default=150)
    veg_price_per_box = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
    )
    non_veg_price_per_box = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "kitchens"
        ordering = ["code", "name"]

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"


class Office(models.Model):
    """Corporate office customer assigned to a specific preparation kitchen."""

    name = models.CharField(max_length=120, unique=True)
    code = models.CharField(max_length=20, unique=True)
    address_area = models.CharField(max_length=150)
    contact_person = models.CharField(max_length=100, blank=True, default="")
    contact_phone = models.CharField(max_length=20, blank=True, default="")
    assigned_kitchen = models.ForeignKey(
        Kitchen,
        on_delete=models.PROTECT,
        related_name="offices",
        help_text="Kitchen responsible for preparing lunch boxes for this office.",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "offices"
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.assigned_kitchen.code})"

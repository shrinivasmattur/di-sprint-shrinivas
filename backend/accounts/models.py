"""Custom User model supporting Owner, Kitchen Staff, and Office Coordinator roles."""

from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models


class User(AbstractUser):
    """Application user scoped to a specific operational role."""

    class Role(models.TextChoices):
        OWNER = "OWNER", "Owner / Admin"
        KITCHEN = "KITCHEN", "Kitchen Staff"
        OFFICE = "OFFICE", "Office Coordinator"

    role = models.CharField(
        max_length=16,
        choices=Role.choices,
        default=Role.OFFICE,
        db_index=True,
    )
    office = models.ForeignKey(
        "operations.Office",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="users",
        help_text="Required when role is OFFICE.",
    )
    kitchen = models.ForeignKey(
        "operations.Kitchen",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="staff_users",
        help_text="Required when role is KITCHEN.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "users"
        ordering = ["username"]

    def clean(self) -> None:
        super().clean()
        if self.role == self.Role.OFFICE and not self.office_id:
            raise ValidationError({"office": "An office user must be linked to an office."})
        if self.role == self.Role.KITCHEN and not self.kitchen_id:
            raise ValidationError({"kitchen": "A kitchen user must be linked to a kitchen."})

    def __str__(self) -> str:
        return f"{self.username} ({self.role})"

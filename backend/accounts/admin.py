from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    fieldsets = BaseUserAdmin.fieldsets + (
        ("Annapoorna Role & Assignment", {"fields": ("role", "office", "kitchen")}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ("Annapoorna Role & Assignment", {"fields": ("role", "office", "kitchen")}),
    )
    list_display = ("username", "email", "role", "office", "kitchen", "is_active")
    list_filter = ("role", "is_active")

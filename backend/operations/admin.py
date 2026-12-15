from django.contrib import admin

from .models import Kitchen, Office


@admin.register(Kitchen)
class KitchenAdmin(admin.ModelAdmin):
    list_display = (
        "code",
        "name",
        "location",
        "daily_capacity",
        "veg_price_per_box",
        "non_veg_price_per_box",
        "is_active",
    )
    search_fields = ("code", "name", "location")


@admin.register(Office)
class OfficeAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "address_area", "assigned_kitchen", "is_active")
    list_filter = ("assigned_kitchen", "is_active")
    search_fields = ("code", "name", "address_area")

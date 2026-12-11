"""Role-based DRF permission classes."""

from rest_framework.permissions import BasePermission

from .models import User


class IsOwner(BasePermission):
    """Allows access only to authenticated users with role=OWNER."""

    message = "Only Annapoorna owners/admins can access this resource."

    def has_permission(self, request, view) -> bool:
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == User.Role.OWNER
        )


class IsOfficeUser(BasePermission):
    """Allows access only to authenticated office coordinators with an assigned office."""

    message = "Only registered office accounts can access this resource."

    def has_permission(self, request, view) -> bool:
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == User.Role.OFFICE
            and request.user.office_id is not None
        )


class IsKitchenOrOwner(BasePermission):
    """Allows access to kitchen staff (for their kitchen) and owners."""

    message = "Only kitchen staff or owners can access kitchen dashboards."

    def has_permission(self, request, view) -> bool:
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.role == User.Role.OWNER:
            return True
        return request.user.role == User.Role.KITCHEN and request.user.kitchen_id is not None

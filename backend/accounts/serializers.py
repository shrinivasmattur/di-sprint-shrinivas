"""Serializers for user profiles and JWT login/refresh payloads."""

from django.contrib.auth import authenticate
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed

from .authentication import create_token_pair, decode_token
from .models import User


class UserSerializer(serializers.ModelSerializer):
    """Serializes authenticated user metadata along with office/kitchen names."""

    office_name = serializers.CharField(source="office.name", read_only=True, default=None)
    office_code = serializers.CharField(source="office.code", read_only=True, default=None)
    assigned_kitchen_id = serializers.IntegerField(
        source="office.assigned_kitchen_id", read_only=True, default=None
    )
    assigned_kitchen_name = serializers.CharField(
        source="office.assigned_kitchen.name", read_only=True, default=None
    )
    kitchen_name = serializers.CharField(source="kitchen.name", read_only=True, default=None)
    kitchen_code = serializers.CharField(source="kitchen.code", read_only=True, default=None)

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "office",
            "office_name",
            "office_code",
            "assigned_kitchen_id",
            "assigned_kitchen_name",
            "kitchen",
            "kitchen_name",
            "kitchen_code",
        ]


class LoginSerializer(serializers.Serializer):
    """Validates username/password and returns JWT tokens plus user profile."""

    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = authenticate(
            request=self.context.get("request"),
            username=attrs["username"],
            password=attrs["password"],
        )
        if not user or not user.is_active:
            raise AuthenticationFailed("Invalid username or password.")

        tokens = create_token_pair(user)
        return {
            **tokens,
            "user": UserSerializer(user).data,
        }


class RefreshSerializer(serializers.Serializer):
    """Validates refresh token and issues a fresh access/refresh token pair."""

    refresh = serializers.CharField()

    def validate(self, attrs):
        payload = decode_token(attrs["refresh"], expected_type="refresh")
        try:
            user = User.objects.get(pk=payload["sub"], is_active=True)
        except (User.DoesNotExist, KeyError, ValueError) as exc:
            raise AuthenticationFailed("User account not found or inactive.") from exc
        return create_token_pair(user)

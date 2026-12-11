"""JWT authentication backend and token helpers using python-jose."""

from datetime import datetime, timedelta, timezone as dt_timezone

from django.conf import settings
from django.contrib.auth import get_user_model
from jose import JWTError, jwt
from rest_framework.authentication import BaseAuthentication, get_authorization_header
from rest_framework.exceptions import AuthenticationFailed

User = get_user_model()


def _jwt_config() -> dict:
    return getattr(
        settings,
        "JWT_SETTINGS",
        {
            "ACCESS_TOKEN_LIFETIME_SECONDS": 60 * 60 * 8,
            "REFRESH_TOKEN_LIFETIME_SECONDS": 60 * 60 * 24 * 7,
            "ALGORITHM": "HS256",
        },
    )


def create_token(user, token_type: str, lifetime_seconds: int) -> str:
    """Create a signed JWT token for the given user."""
    now = datetime.now(dt_timezone.utc)
    payload = {
        "sub": str(user.pk),
        "username": user.username,
        "role": user.role,
        "token_type": token_type,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(seconds=lifetime_seconds)).timestamp()),
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=_jwt_config()["ALGORITHM"])


def create_token_pair(user) -> dict[str, str]:
    """Issue an access and refresh JWT token pair."""
    cfg = _jwt_config()
    return {
        "access": create_token(user, "access", cfg["ACCESS_TOKEN_LIFETIME_SECONDS"]),
        "refresh": create_token(user, "refresh", cfg["REFRESH_TOKEN_LIFETIME_SECONDS"]),
    }


def decode_token(token: str, expected_type: str) -> dict:
    """Validate JWT signature, expiration, and expected token_type."""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[_jwt_config()["ALGORITHM"]])
    except JWTError as exc:
        raise AuthenticationFailed("Invalid or expired authentication token.") from exc

    if payload.get("token_type") != expected_type:
        raise AuthenticationFailed(f"Expected {expected_type} token.")
    return payload


class JWTAuthentication(BaseAuthentication):
    """DRF authentication class extracting Bearer JWT tokens."""

    keyword = "Bearer"

    def authenticate(self, request):
        auth = get_authorization_header(request).split()
        if not auth:
            return None
        if len(auth) != 2 or auth[0].decode("utf-8").lower() != self.keyword.lower():
            raise AuthenticationFailed("Invalid Authorization header format.")

        token = auth[1].decode("utf-8")
        payload = decode_token(token, expected_type="access")

        try:
            user = User.objects.select_related("office", "office__assigned_kitchen", "kitchen").get(
                pk=payload["sub"], is_active=True
            )
        except (User.DoesNotExist, KeyError, ValueError) as exc:
            raise AuthenticationFailed("User account not found or inactive.") from exc

        return (user, payload)

    def authenticate_header(self, request) -> str:
        return self.keyword

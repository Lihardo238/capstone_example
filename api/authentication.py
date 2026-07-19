"""JWT authentication for the API's custom User model."""

from datetime import datetime, timedelta, timezone

import jwt
from django.conf import settings
from rest_framework import authentication, exceptions, permissions

from api.models import User


def create_access_token(user):
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user.id),
        "iat": now,
        "exp": now + timedelta(seconds=settings.JWT_ACCESS_TOKEN_LIFETIME),
        "type": "access",
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


class JWTAuthentication(authentication.BaseAuthentication):
    keyword = "Bearer"

    def authenticate(self, request):
        header = authentication.get_authorization_header(request).split()
        if not header:
            return None
        if header[0].decode("ascii", errors="ignore").lower() != self.keyword.lower():
            return None
        if len(header) != 2:
            raise exceptions.AuthenticationFailed("Invalid Authorization header.")

        try:
            payload = jwt.decode(
                header[1],
                settings.SECRET_KEY,
                algorithms=[settings.JWT_ALGORITHM],
            )
            if payload.get("type") != "access":
                raise exceptions.AuthenticationFailed("Invalid token type.")
            user = User.objects.get(id=payload["sub"], is_active=True)
        except jwt.ExpiredSignatureError as exc:
            raise exceptions.AuthenticationFailed("Token has expired.") from exc
        except (jwt.InvalidTokenError, KeyError, ValueError, User.DoesNotExist) as exc:
            raise exceptions.AuthenticationFailed("Invalid token.") from exc

        return user, payload

    def authenticate_header(self, request):
        return self.keyword


class HasAccessToken(permissions.BasePermission):
    """Permission compatible with the project's non-Django-auth User model."""

    def has_permission(self, request, view):
        return request.auth is not None

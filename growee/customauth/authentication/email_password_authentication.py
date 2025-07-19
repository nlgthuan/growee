from typing import Any

from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.request import Request

from growee.users.models import User


class EmailPasswordAuthentication(BaseAuthentication):
    def authenticate(self, request: Request) -> tuple[Any, Any] | None:
        email = request.data.get("email")

        if not email:
            return None

        user = User.objects.filter(email=email).first()
        if not user:
            raise AuthenticationFailed

        password = request.data.get("password", "")
        if user.check_password(password) and self._user_can_authenticate(user):
            return user, None

        raise AuthenticationFailed

    def _user_can_authenticate(self, user):
        """
        Reject users with is_active=False. Custom user models that don't have
        that attribute are allowed.
        """
        return getattr(user, "is_active", True)

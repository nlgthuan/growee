from typing import Any

from django.http.request import HttpRequest
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from growee.users.models import User


class EmailPasswordAuthentication(BaseAuthentication):
    def authenticate(self, request: HttpRequest) -> tuple[Any, Any] | None:
        email = request.POST.get("email")

        if not email:
            return None

        user = User.objects.filter(email=email).first()
        if not user:
            raise AuthenticationFailed

        password = request.POST.get("password", "")
        if user.check_password(password) and user.is_active:
            return user, None

        raise AuthenticationFailed

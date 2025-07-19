from typing import Any

from django.utils.translation import gettext_lazy as _
from rest_framework.authentication import BaseAuthentication
from rest_framework.authentication import get_authorization_header
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.request import Request

from growee.customauth.models.token_session import TokenSession


class TokenSessionAuthentication(BaseAuthentication):
    prefix = "Bearer"
    invalid_token_msg = _("Invalid token.")
    user_inactive_msg = _("User inactive or deleted.")

    def authenticate(self, request: Request) -> tuple[Any, Any] | None:
        auth = get_authorization_header(request).split()
        if not auth:
            return None
        if auth[0].decode("utf-8").lower() != self.prefix.lower():
            return None
        if len(auth) != 2:  # noqa: PLR2004
            raise AuthenticationFailed(self.invalid_token_msg)

        token_key = auth[1].decode("utf-8").strip()
        token = TokenSession.objects.filter(token_key=token_key).first()
        if not token or token.is_expired():
            raise AuthenticationFailed(self.invalid_token_msg)

        user = token.user
        if not user.is_active:
            raise AuthenticationFailed(self.user_inactive_msg)

        return user, token

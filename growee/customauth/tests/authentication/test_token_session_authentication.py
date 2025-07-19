import pytest
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.test import APIRequestFactory

from growee.customauth.authentication import TokenSessionAuthentication
from growee.customauth.tests.factories import TokenSessionFactory
from growee.users.tests.factories import UserFactory


@pytest.mark.django_db
class TestTokenSessionAuthentication:
    def setup_method(self):
        self.auth = TokenSessionAuthentication()
        self.factory = APIRequestFactory()

    def test_authenticate_with_valid_credentials(self):
        user = UserFactory()
        token = TokenSessionFactory(user=user)

        request = self.factory.post("/", HTTP_AUTHORIZATION=f"Bearer {token.token_key}")
        authenticated = self.auth.authenticate(request)

        assert authenticated is not None
        assert authenticated[0] == user
        assert authenticated[1] == token

    def test_authenticate_returns_none_when_no_headers_found(self):
        request = self.factory.post("/")
        authenticated = self.auth.authenticate(request)

        assert authenticated is None

    def test_authenticate_returns_none_when_using_headers_with_different_prefix(self):
        request = self.factory.post("/", HTTP_AUTHORIZATION="Another token")
        authenticated = self.auth.authenticate(request)

        assert authenticated is None

    def test_authenticate_raises_when_invalid_headers(self):
        request = self.factory.post("/", HTTP_AUTHORIZATION="Bearer token has spaces")

        with pytest.raises(AuthenticationFailed):
            self.auth.authenticate(request)

    def test_authenticate_raises_when_token_notfound(self):
        request = self.factory.post("/", HTTP_AUTHORIZATION="Bearer wrongtoken")

        with pytest.raises(AuthenticationFailed):
            self.auth.authenticate(request)

    def test_authenticate_raises_when_user_inactive(self):
        user = UserFactory(is_active=False)
        token = TokenSessionFactory(user=user)
        request = self.factory.post("/", HTTP_AUTHORIZATION=f"Bearer {token.token_key}")

        with pytest.raises(AuthenticationFailed):
            self.auth.authenticate(request)

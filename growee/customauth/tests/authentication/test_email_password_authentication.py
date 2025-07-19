import pytest
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.test import APIRequestFactory
from rest_framework.views import APIView

from growee.customauth.authentication.email_password_authentication import (
    EmailPasswordAuthentication,
)
from growee.users.tests.factories import UserFactory


@pytest.mark.django_db
class TestEmailPasswordAuthentication:
    def setup_method(self):
        self.auth = EmailPasswordAuthentication()
        self.factory = APIRequestFactory()

    def make_request(self, data):
        class DummyView(APIView):
            pass

        request = self.factory.post("/", data)
        return DummyView().initialize_request(request)

    def test_authenticate_with_valid_credentials(self):
        password = "testpassword123"  # noqa: S105
        user = UserFactory(password=password)

        request = self.make_request({"email": user.email, "password": password})
        authenticated = self.auth.authenticate(request)

        assert authenticated is not None
        assert authenticated[0] == user
        assert authenticated[1] is None

    def test_authenticate_returns_none_when_no_email(self):
        request = self.make_request({"password": "somepassword"})

        authenticated = self.auth.authenticate(request)

        assert authenticated is None

    def test_authenticate_raises_when_user_not_found(self):
        request = self.make_request(
            {"email": "nonexistent@example.com", "password": "somepassword"},
        )

        with pytest.raises(AuthenticationFailed):
            self.auth.authenticate(request)

    def test_authenticate_raises_when_wrong_password(self):
        user = UserFactory(password="correctpassword")  # noqa: S106

        request = self.make_request(
            {"email": user.email, "password": "wrongpassword"},
        )

        with pytest.raises(AuthenticationFailed):
            self.auth.authenticate(request)

    def test_authenticate_raises_when_no_password(self):
        user = UserFactory()

        request = self.make_request({"email": user.email})

        with pytest.raises(AuthenticationFailed):
            self.auth.authenticate(request)

    def test_authenticate_raises_when_empty_password(self):
        user = UserFactory(password="actualpassword")  # noqa: S106

        request = self.make_request({"email": user.email, "password": ""})

        with pytest.raises(AuthenticationFailed):
            self.auth.authenticate(request)

    def test_authenticate_raises_when_user_inactive(self):
        password = "testpassword123"  # noqa: S105
        user = UserFactory(password=password, is_active=False)

        request = self.make_request({"email": user.email, "password": password})

        with pytest.raises(AuthenticationFailed):
            self.auth.authenticate(request)

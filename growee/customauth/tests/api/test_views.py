from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from growee.customauth.models import TokenSession
from growee.users.tests.factories import UserFactory


class TestLoginView(APITestCase):
    def setUp(self):
        self.user = UserFactory()
        self.password = "testpassword123"  # noqa: S105
        self.user.set_password(self.password)
        self.user.save()

        self.login_url = reverse("api:login")

    def test_successful_login(self):
        response = self.client.post(
            self.login_url,
            {
                "email": self.user.email,
                "password": self.password,
            },
            headers={"user-agent": "Mozilla/5.0 Test Agent"},
        )

        token_session = TokenSession.objects.get(user=self.user)

        assert response.status_code == status.HTTP_200_OK

        assert response.data == {
            "token": token_session.token_key,
            "expires_at": token_session.expires_at,
            "user_id": self.user.id,
            "email": self.user.email,
        }

        assert token_session.user == self.user
        assert token_session.ip_address is not None
        assert token_session.user_agent == "Mozilla/5.0 Test Agent"

    def test_login_wrong_password(self):
        response = self.client.post(
            self.login_url,
            {
                "email": self.user.email,
                "password": "wrongpassword",
            },
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert "token" not in response.data

    def test_login_nonexistent_user(self):
        response = self.client.post(
            self.login_url,
            {
                "email": "nonexistent@example.com",
                "password": "somepassword",
            },
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert "token" not in response.data

    def test_login_missing_email(self):
        response = self.client.post(
            self.login_url,
            {
                "password": "somepassword",
            },
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert "token" not in response.data

    def test_login_missing_password(self):
        response = self.client.post(
            self.login_url,
            {
                "email": self.user.email,
            },
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert "token" not in response.data

    def test_login_empty_password(self):
        response = self.client.post(
            self.login_url,
            {
                "email": self.user.email,
                "password": "",
            },
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert "token" not in response.data

    def test_login_inactive_user(self):
        self.user.is_active = False
        self.user.save()

        response = self.client.post(
            self.login_url,
            {
                "email": self.user.email,
                "password": "testpassword123",
            },
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert "token" not in response.data

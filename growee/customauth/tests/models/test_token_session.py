from datetime import timedelta

import pytest
from django.conf import settings
from freezegun import freeze_time

from growee.customauth.models.token_session import TokenSession
from growee.users.tests.factories import UserFactory


@pytest.mark.django_db
class TestTokenSessionManager:
    def test_create_generates_token_key(self):
        user = UserFactory()
        ip_address = "192.168.1.1"
        user_agent = "Mozilla/5.0"

        token_session = TokenSession.objects.create(
            user=user,
            ip_address=ip_address,
            user_agent=user_agent,
        )

        assert token_session.token_key
        assert len(token_session.token_key) == 64  # noqa: PLR2004
        assert token_session.user == user
        assert token_session.ip_address == ip_address
        assert token_session.user_agent == user_agent


@pytest.mark.django_db
class TestTokenSession:
    def test_str_representation(self):
        user = UserFactory()
        token_session = TokenSession.objects.create(
            user=user,
            ip_address="192.168.1.1",
            user_agent="Test Agent",
        )

        assert str(token_session) == f"TokenSession: #{token_session.token_key}"

    def test_expires_at_property(self):
        user = UserFactory()

        token_session = TokenSession.objects.create(
            user=user,
            ip_address="192.168.1.1",
            user_agent="Test Agent",
        )

        expected_expiry = token_session.created + settings.TOKEN_SESSION_TTL
        assert token_session.expires_at == expected_expiry

    def test_is_expired(self):
        user = UserFactory()

        token_session = TokenSession.objects.create(
            user=user,
            ip_address="192.168.1.1",
            user_agent="Test Agent",
        )

        # Not expired immediately after creation
        assert not token_session.is_expired()

        # Move past expiry time
        past_expiry = token_session.expires_at + timedelta(seconds=1)
        with freeze_time(past_expiry):
            assert token_session.is_expired()

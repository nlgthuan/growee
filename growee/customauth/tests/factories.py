from factory import LazyFunction
from factory import SubFactory
from factory.django import DjangoModelFactory

from growee.customauth.models import TokenSession
from growee.customauth.services.crypto import create_token_key
from growee.users.tests.factories import UserFactory


class TokenSessionFactory(DjangoModelFactory[TokenSession]):
    token_key = LazyFunction(create_token_key)
    user = SubFactory(UserFactory)
    ip_address = "127.0.0.1"
    user_agent = "Test User Agent"

    class Meta:
        model = TokenSession

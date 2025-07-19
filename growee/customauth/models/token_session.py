from django.conf import settings
from django.db import models
from django.utils import timezone

from growee.customauth.services.crypto import create_token_key
from growee.users.models import User


class TokenSessionManager(models.Manager):
    def create(self, user, ip_address, user_agent, **kwargs):
        if not kwargs.get("token_key"):
            kwargs["token_key"] = create_token_key()

        return super().create(
            user=user,
            ip_address=ip_address,
            user_agent=user_agent,
            **kwargs,
        )


class TokenSession(models.Model):
    token_key = models.CharField(max_length=64, unique=True)
    user = models.ForeignKey(
        User,
        null=False,
        blank=False,
        related_name="auth_token_set",
        on_delete=models.CASCADE,
    )
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    last_used = models.DateTimeField(auto_now=True)
    created = models.DateTimeField(auto_now_add=True)

    objects = TokenSessionManager()

    class Meta:
        verbose_name = "Token Session"
        verbose_name_plural = "Token Sessions"
        ordering = ["-created"]

    def __str__(self):
        return f"TokenSession: #{self.token_key}"

    def is_expired(self):
        return timezone.now() > self.expires_at

    @property
    def expires_at(self):
        return self.created + settings.TOKEN_SESSION_TTL

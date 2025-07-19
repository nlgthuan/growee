import contextlib

from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class CustomAuthConfig(AppConfig):
    name = "growee.customauth"
    verbose_name = _("Custom Authentication")

    def ready(self):
        with contextlib.suppress(ImportError):
            import growee.customauth.signals  # noqa: F401, PLC0415

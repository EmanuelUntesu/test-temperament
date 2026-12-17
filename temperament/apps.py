from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class TemperamentConfig(AppConfig):
    name = "temperament"
    verbose_name = _("Test de tempérament")

    def ready(self):
        from . import signaux  # noqa: F401

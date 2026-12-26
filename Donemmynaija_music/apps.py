from django.apps import AppConfig


class DonemmynaijaMusicConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "Donemmynaija_music"

    def ready(self):
        from . import signals  # noqa: F401
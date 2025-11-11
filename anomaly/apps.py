"""App configuration for anomaly detection service."""

from django.apps import AppConfig


class AnomalyConfig(AppConfig):
    """Configuration for the anomaly detection app."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'anomaly'
    verbose_name = 'Anomaly Detection'

    def ready(self):
        """Import signal handlers when app is ready."""
        # Import signals here if needed
        pass

from django.apps import AppConfig
from django.apps import AppConfig


class DashboardConfig(AppConfig):
    name = 'dashboard'

    def ready(self):
        from . import signals

class DashboardConfig(AppConfig):
    name = 'dashboard'
    def ready(self):
        from . import signals
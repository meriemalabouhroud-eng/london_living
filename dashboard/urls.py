from django.urls import path
from . import views
urlpatterns = [
    path("", views.home, name="dashboard"),
    path("favourites/add/", views.add_favourite, name="add_favourite"),
    path("favourites/<int:pk>/remove/", views.remove_favourite, name="remove_favourite"),
    path("notifications/", views.notification_list, name="notification_list"),
    path("notifications/<int:pk>/read/", views.mark_read, name="mark_read"),
    path("analytics/", views.analytics, name="analytics"),
    path("analytics/applications/", views.application_analytics, name="application_analytics"),
]
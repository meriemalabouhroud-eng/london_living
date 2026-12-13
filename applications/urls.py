from django.urls import path
from . import views

urlpatterns = [
    path("universities/", views.university_list, name="university_list"),
    path("universities/add/", views.university_add, name="university_add"),
    path("universities/<int:pk>/edit/", views.university_edit, name="university_edit"),
    path("universities/<int:pk>/delete/", views.university_delete, name="university_delete"),
]

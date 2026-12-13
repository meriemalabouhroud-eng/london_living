from django.urls import path
from . import views

urlpatterns = [
    path("universities/", views.university_list, name="university_list"),
    path("universities/add/", views.university_add, name="university_add"),
    path("universities/<int:pk>/edit/", views.university_edit, name="university_edit"),
    path("universities/<int:pk>/delete/", views.university_delete, name="university_delete"),
    path("students/", views.student_list, name="student_list"),
    path("students/add/", views.student_form, name="student_add"),
    path("students/<int:pk>/edit/", views.student_form, name="student_edit"),
    path("students/<int:pk>/delete/", views.student_delete, name="student_delete"),
    path("guarantors/", views.guarantor_list, name="guarantor_list"),
    path("guarantors/add/", views.guarantor_form, name="guarantor_add"),
    path("guarantors/<int:pk>/edit/", views.guarantor_form, name="guarantor_edit"),
    path("guarantors/<int:pk>/delete/", views.guarantor_delete, name="guarantor_delete"),
    path("students/<int:student_id>/documents/", views.document_list, name="document_list"),
    path("documents/<int:pk>/delete/", views.document_delete, name="document_delete"),
    path("applications/", views.application_list, name="application_list"),
    path("applications/add/", views.application_form, name="application_add"),
    path("applications/<int:pk>/edit/", views.application_form, name="application_edit"),
    path("applications/<int:pk>/", views.application_detail, name="application_detail"),
    path("applications/<int:application_id>/offer/", views.offer_add, name="offer_add"),
    path("bookings/", views.booking_list, name="booking_list"),
    path("bookings/<int:pk>/<str:status>/", views.booking_status, name="booking_status"),
]

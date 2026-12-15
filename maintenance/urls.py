from django.urls import path

from . import views

urlpatterns = [
    path("", views.request_list, name="request_list"),
    path("new/", views.request_create, name="request_create"),
    path("<int:pk>/status/", views.change_status, name="change_status"),
    path("<int:pk>/work-order/", views.work_order_create, name="work_order_create"),
    path("complaints/", views.complaint_list, name="complaint_list"),
    path("complaints/new/", views.complaint_create, name="complaint_create"),
    path("complaints/<int:pk>/", views.complaint_answer, name="complaint_answer"),
    path("<int:pk>/confirm/", views.confirm_request, name="confirm_request"),
]
from django.urls import path
from . import views

urlpatterns = [
    path('agreements/', views.agreement_list, name="agreement_list"),
    path('agreements/add/', views.agreement_add, name="agreement_add"),
    path('agreements/<int:pk>/', views.agreement_detail, name="agreement_detail"),
    path('agreements/edit/<int:pk>/', views.agreement_edit, name="agreement_edit"),
    path('agreements/next/<int:pk>/', views.agreement_next, name="agreement_next"),
    path('agreements/cancel/<int:pk>/', views.agreement_cancel, name="agreement_cancel"),
    path('agreements/<int:pk>/version/', views.version_add, name="version_add"),
    path('versions/edit/<int:pk>/', views.version_edit, name="version_edit"),
    path('agreements/<int:pk>/check/', views.righttorent_add, name="righttorent_add"),
    path('agreements/<int:pk>/schedule/', views.schedule, name="schedule"),
    path('dues/invoice/<int:pk>/', views.invoice_create, name="invoice_create"),
    path('invoices/', views.invoice_list, name="invoice_list"),
    path('invoices/<int:pk>/', views.invoice_detail, name="invoice_detail"),
    path('payments/', views.payment_list, name="payment_list"),
    path('payments/add/', views.payment_add, name="payment_add"),
    path('payments/<int:pk>/', views.payment_detail, name="payment_detail"),
    path('payments/correct/<int:pk>/', views.payment_correct, name="payment_correct"),
    path('agreements/<int:pk>/deposit/', views.deposit_detail, name="deposit_detail"),
    path('deposits/reverse/<int:pk>/', views.deposit_reverse, name="deposit_reverse"),
]
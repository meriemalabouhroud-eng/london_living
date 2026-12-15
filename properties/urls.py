from django.urls import path
from . import views
from . import views_facilities
from . import views_unavailable
from . import views_inspections
from . import views_availability

urlpatterns = [
    path('rooms/', views.room_list, name='room_list'),
    path('rooms/add/', views.room_add, name='room_add'),
    path('rooms/edit/<int:pk>/', views.room_edit, name='room_edit'),
    path('rooms/delete/<int:pk>/', views.room_delete, name='room_delete'),
    path('rooms/history/<int:pk>/', views.room_history, name='room_history'),

    path('residences/', views.residence_list, name='residence_list'),
    path('residences/add/', views.residence_add, name='residence_add'),
    path('residences/edit/<int:pk>/', views.residence_edit, name='residence_edit'),
    path('residences/delete/<int:pk>/', views.residence_delete, name='residence_delete'),

    path('buildings/', views.building_list, name='building_list'),
    path('buildings/add/', views.building_add, name='building_add'),
    path('buildings/edit/<int:pk>/', views.building_edit, name='building_edit'),
    path('buildings/delete/<int:pk>/', views.building_delete, name='building_delete'),

    path('types/', views.type_list, name='type_list'),
    path('types/add/', views.type_add, name='type_add'),
    path('types/edit/<int:pk>/', views.type_edit, name='type_edit'),
    path('types/delete/<int:pk>/', views.type_delete, name='type_delete'),

    path('pricing/', views.pricing_list, name='pricing_list'),
    path('pricing/add/', views.pricing_add, name='pricing_add'),
    path('pricing/edit/<int:pk>/', views.pricing_edit, name='pricing_edit'),
    path('pricing/delete/<int:pk>/', views.pricing_delete, name='pricing_delete'),

    path('facilities/', views_facilities.facility_list, name='facility_list'),
    path('facilities/add/', views_facilities.facility_add, name='facility_add'),
    path('facilities/edit/<int:pk>/', views_facilities.facility_edit, name='facility_edit'),
    path('facilities/delete/<int:pk>/', views_facilities.facility_delete, name='facility_delete'),

    path('estimate/', views.cost_estimate, name='cost_estimate'),
    path('unavailable/', views_unavailable.unavailable_list, name='unavailable_list'),
    path('unavailable/add/', views_unavailable.unavailable_add, name='unavailable_add'),
    path('unavailable/edit/<int:pk>/', views_unavailable.unavailable_edit, name='unavailable_edit'),
    path('unavailable/delete/<int:pk>/', views_unavailable.unavailable_delete, name='unavailable_delete'),
    path('inspections/', views_inspections.inspection_list, name='inspection_list'),
    path('inspections/add/', views_inspections.inspection_add, name='inspection_add'),
    path('inspections/edit/<int:pk>/', views_inspections.inspection_edit, name='inspection_edit'),
    path('inspections/delete/<int:pk>/', views_inspections.inspection_delete, name='inspection_delete'),
        path('availability/', views_availability.availability_search, name='availability_search'),
]
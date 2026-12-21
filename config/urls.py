from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('properties.urls')),
    path('', include('accounts.urls')),
    path('', include('applications.urls')),
    path('maintenance/', include('maintenance.urls')),
    path('', include('dashboard.urls')),
    path('', include('finance.urls')),    
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
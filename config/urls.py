"""URL configuration for anomaly detection service."""

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('anomaly.urls')),
]

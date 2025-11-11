"""URL routing for anomaly detection app."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AnomalyJobViewSet, DetectedAnomalyViewSet

router = DefaultRouter()
router.register(r'anomaly-jobs', AnomalyJobViewSet, basename='anomaly-job')
router.register(r'anomalies', DetectedAnomalyViewSet, basename='anomaly')

urlpatterns = [
    path('', include(router.urls)),
]

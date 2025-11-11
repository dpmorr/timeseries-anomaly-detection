"""Django admin for anomaly detection service."""

from django.contrib import admin
from .models import AnomalyJob, DetectedAnomaly, TimeSeriesDataPoint


@admin.register(AnomalyJob)
class AnomalyJobAdmin(admin.ModelAdmin):
    """Admin for AnomalyJob model."""

    list_display = [
        'id',
        'project_id',
        'metric_name',
        'status',
        'total_anomalies',
        'sensitivity',
        'created_at',
        'completed_at',
    ]

    list_filter = [
        'status',
        'created_at',
        'completed_at',
    ]

    search_fields = [
        'id',
        'project_id',
        'metric_name',
    ]

    readonly_fields = [
        'id',
        'created_at',
        'updated_at',
        'started_at',
        'completed_at',
        'total_anomalies',
        'summary',
    ]

    fieldsets = (
        ('Basic Information', {
            'fields': (
                'id',
                'project_id',
                'metric_name',
                'status',
            )
        }),
        ('Detection Parameters', {
            'fields': (
                'detection_methods',
                'sensitivity',
            )
        }),
        ('Results', {
            'fields': (
                'total_anomalies',
                'summary',
                'error_message',
            )
        }),
        ('Timestamps', {
            'fields': (
                'created_at',
                'updated_at',
                'started_at',
                'completed_at',
            )
        }),
    )

    def has_add_permission(self, request):
        """Prevent manual creation via admin."""
        return False


@admin.register(DetectedAnomaly)
class DetectedAnomalyAdmin(admin.ModelAdmin):
    """Admin for DetectedAnomaly model."""

    list_display = [
        'id',
        'job',
        'timestamp',
        'anomaly_type',
        'severity',
        'actual_value',
        'confidence',
        'detection_method',
        'created_at',
    ]

    list_filter = [
        'anomaly_type',
        'severity',
        'detection_method',
        'timestamp',
        'created_at',
    ]

    search_fields = [
        'id',
        'job__id',
        'job__project_id',
        'description',
    ]

    readonly_fields = [
        'id',
        'job',
        'timestamp',
        'anomaly_type',
        'severity',
        'actual_value',
        'expected_value',
        'deviation',
        'confidence',
        'description',
        'recommendation',
        'detection_method',
        'metadata',
        'created_at',
    ]

    fieldsets = (
        ('Job Information', {
            'fields': (
                'id',
                'job',
                'timestamp',
            )
        }),
        ('Anomaly Details', {
            'fields': (
                'anomaly_type',
                'severity',
                'detection_method',
                'confidence',
            )
        }),
        ('Values', {
            'fields': (
                'actual_value',
                'expected_value',
                'deviation',
            )
        }),
        ('Context', {
            'fields': (
                'description',
                'recommendation',
                'metadata',
            )
        }),
        ('Timestamps', {
            'fields': (
                'created_at',
            )
        }),
    )

    def has_add_permission(self, request):
        """Prevent manual creation via admin."""
        return False

    def has_change_permission(self, request, obj=None):
        """Prevent editing via admin."""
        return False


@admin.register(TimeSeriesDataPoint)
class TimeSeriesDataPointAdmin(admin.ModelAdmin):
    """Admin for TimeSeriesDataPoint model."""

    list_display = [
        'id',
        'job',
        'timestamp',
        'value',
        'label',
        'created_at',
    ]

    list_filter = [
        'timestamp',
        'created_at',
    ]

    search_fields = [
        'id',
        'job__id',
        'job__project_id',
        'label',
    ]

    readonly_fields = [
        'id',
        'job',
        'timestamp',
        'value',
        'label',
        'created_at',
    ]

    def has_add_permission(self, request):
        """Prevent manual creation via admin."""
        return False

    def has_change_permission(self, request, obj=None):
        """Prevent editing via admin."""
        return False

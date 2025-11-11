"""DRF serializers for anomaly detection service."""

from rest_framework import serializers
from .models import AnomalyJob, DetectedAnomaly, TimeSeriesDataPoint


class TimeSeriesDataPointSerializer(serializers.Serializer):
    """Serializer for time-series data points."""
    timestamp = serializers.DateTimeField()
    value = serializers.FloatField()
    label = serializers.CharField(required=False, allow_blank=True)


class TimeSeriesDataPointModelSerializer(serializers.ModelSerializer):
    """Model serializer for time-series data points."""

    class Meta:
        model = TimeSeriesDataPoint
        fields = ['id', 'timestamp', 'value', 'label', 'created_at']
        read_only_fields = ['id', 'created_at']


class DetectedAnomalySerializer(serializers.ModelSerializer):
    """Serializer for detected anomalies."""

    class Meta:
        model = DetectedAnomaly
        fields = [
            'id',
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
        read_only_fields = ['id', 'created_at']


class AnomalyJobSerializer(serializers.ModelSerializer):
    """Serializer for anomaly detection jobs."""
    anomalies = DetectedAnomalySerializer(many=True, read_only=True)
    data_points = TimeSeriesDataPointModelSerializer(many=True, read_only=True)

    class Meta:
        model = AnomalyJob
        fields = [
            'id',
            'project_id',
            'metric_name',
            'status',
            'detection_methods',
            'sensitivity',
            'total_anomalies',
            'summary',
            'error_message',
            'created_at',
            'updated_at',
            'started_at',
            'completed_at',
            'anomalies',
            'data_points',
        ]
        read_only_fields = [
            'id',
            'status',
            'total_anomalies',
            'summary',
            'error_message',
            'created_at',
            'updated_at',
            'started_at',
            'completed_at',
        ]


class AnomalyJobListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for listing anomaly jobs."""

    class Meta:
        model = AnomalyJob
        fields = [
            'id',
            'project_id',
            'metric_name',
            'status',
            'total_anomalies',
            'created_at',
            'updated_at',
            'completed_at',
        ]
        read_only_fields = fields


class AnomalyDetectionRequestSerializer(serializers.Serializer):
    """Serializer for anomaly detection requests."""
    project_id = serializers.CharField(max_length=255)
    metric_name = serializers.CharField(max_length=255)
    data_points = TimeSeriesDataPointSerializer(many=True)
    detection_methods = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        default=['level_shift', 'volatility_shift', 'persist']
    )
    sensitivity = serializers.FloatField(
        required=False,
        default=0.5,
        min_value=0.0,
        max_value=1.0
    )

    def validate_data_points(self, value):
        """Validate data points."""
        if len(value) < 2:
            raise serializers.ValidationError(
                "At least 2 data points are required for anomaly detection."
            )
        return value

    def validate_detection_methods(self, value):
        """Validate detection methods."""
        valid_methods = [
            'level_shift',
            'volatility_shift',
            'persist',
            'seasonal',
            'autoregression',
            'threshold',
            'quantile',
            'iqr',
        ]
        for method in value:
            if method not in valid_methods:
                raise serializers.ValidationError(
                    f"Invalid detection method: {method}. "
                    f"Valid methods: {', '.join(valid_methods)}"
                )
        return value


class AnomalyDetectionResponseSerializer(serializers.Serializer):
    """Serializer for anomaly detection responses."""
    job_id = serializers.UUIDField()
    project_id = serializers.CharField()
    metric_name = serializers.CharField()
    status = serializers.CharField()
    total_anomalies = serializers.IntegerField()
    anomalies = DetectedAnomalySerializer(many=True)
    summary = serializers.CharField()
    created_at = serializers.DateTimeField()
    completed_at = serializers.DateTimeField(allow_null=True)

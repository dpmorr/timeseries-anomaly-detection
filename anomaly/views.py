"""DRF ViewSet for anomaly detection API."""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django.db import transaction

from .models import AnomalyJob, DetectedAnomaly, TimeSeriesDataPoint
from .serializers import (
    AnomalyJobSerializer,
    AnomalyJobListSerializer,
    AnomalyDetectionRequestSerializer,
    AnomalyDetectionResponseSerializer,
    DetectedAnomalySerializer,
)
from .detectors import AnomalyDetectorEngine, generate_summary


class AnomalyJobViewSet(viewsets.ModelViewSet):
    """ViewSet for managing anomaly detection jobs."""

    queryset = AnomalyJob.objects.all()
    serializer_class = AnomalyJobSerializer

    def get_serializer_class(self):
        """Return appropriate serializer class."""
        if self.action == 'list':
            return AnomalyJobListSerializer
        return AnomalyJobSerializer

    def get_queryset(self):
        """Get queryset with optional filtering."""
        queryset = AnomalyJob.objects.all()

        # Filter by project_id
        project_id = self.request.query_params.get('project_id')
        if project_id:
            queryset = queryset.filter(project_id=project_id)

        # Filter by status
        job_status = self.request.query_params.get('status')
        if job_status:
            queryset = queryset.filter(status=job_status)

        # Filter by metric_name
        metric_name = self.request.query_params.get('metric_name')
        if metric_name:
            queryset = queryset.filter(metric_name=metric_name)

        return queryset

    @action(detail=False, methods=['post'])
    def detect(self, request):
        """Detect anomalies in time-series data.

        POST /api/anomaly-jobs/detect/
        {
            "project_id": "project-123",
            "metric_name": "cost",
            "data_points": [
                {"timestamp": "2024-01-01T00:00:00Z", "value": 100.0},
                {"timestamp": "2024-01-02T00:00:00Z", "value": 150.0}
            ],
            "detection_methods": ["level_shift", "volatility_shift"],
            "sensitivity": 0.5
        }
        """
        # Validate request
        request_serializer = AnomalyDetectionRequestSerializer(data=request.data)
        if not request_serializer.is_valid():
            return Response(
                request_serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        validated_data = request_serializer.validated_data

        try:
            with transaction.atomic():
                # Create job
                job = AnomalyJob.objects.create(
                    project_id=validated_data['project_id'],
                    metric_name=validated_data['metric_name'],
                    detection_methods=validated_data.get('detection_methods', []),
                    sensitivity=validated_data.get('sensitivity', 0.5),
                    status='processing',
                    started_at=timezone.now()
                )

                # Store data points
                data_points = []
                for point_data in validated_data['data_points']:
                    data_points.append(TimeSeriesDataPoint(
                        job=job,
                        timestamp=point_data['timestamp'],
                        value=point_data['value'],
                        label=point_data.get('label', '')
                    ))
                TimeSeriesDataPoint.objects.bulk_create(data_points)

                # Run anomaly detection
                detector = AnomalyDetectorEngine(
                    sensitivity=validated_data.get('sensitivity', 0.5)
                )

                # Convert data points for detector
                detector_data_points = [
                    {
                        'timestamp': point_data['timestamp'],
                        'value': point_data['value'],
                        'label': point_data.get('label', '')
                    }
                    for point_data in validated_data['data_points']
                ]

                # Detect anomalies
                detected_anomalies = detector.detect(
                    data_points=detector_data_points,
                    metric_name=validated_data['metric_name'],
                    project_id=validated_data['project_id']
                )

                # Store detected anomalies
                anomaly_objects = []
                for anomaly in detected_anomalies:
                    anomaly_objects.append(DetectedAnomaly(
                        job=job,
                        timestamp=anomaly.timestamp,
                        anomaly_type=anomaly.anomaly_type,
                        severity=anomaly.severity,
                        actual_value=anomaly.actual_value,
                        expected_value=anomaly.expected_value,
                        deviation=anomaly.deviation,
                        confidence=anomaly.confidence,
                        description=anomaly.description,
                        recommendation=anomaly.recommendation,
                        detection_method=anomaly.detection_method
                    ))

                DetectedAnomaly.objects.bulk_create(anomaly_objects)

                # Update job
                job.total_anomalies = len(detected_anomalies)
                job.summary = generate_summary(detected_anomalies)
                job.status = 'completed'
                job.completed_at = timezone.now()
                job.save()

                # Prepare response
                response_data = {
                    'job_id': job.id,
                    'project_id': job.project_id,
                    'metric_name': job.metric_name,
                    'status': job.status,
                    'total_anomalies': job.total_anomalies,
                    'anomalies': DetectedAnomalySerializer(
                        job.anomalies.all(),
                        many=True
                    ).data,
                    'summary': job.summary,
                    'created_at': job.created_at,
                    'completed_at': job.completed_at,
                }

                response_serializer = AnomalyDetectionResponseSerializer(data=response_data)
                response_serializer.is_valid(raise_exception=True)

                return Response(
                    response_serializer.data,
                    status=status.HTTP_201_CREATED
                )

        except Exception as e:
            # Update job status to failed
            if 'job' in locals():
                job.status = 'failed'
                job.error_message = str(e)
                job.completed_at = timezone.now()
                job.save()

            return Response(
                {'error': f'Anomaly detection failed: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=True, methods=['get'])
    def anomalies(self, request, pk=None):
        """Get anomalies for a specific job.

        GET /api/anomaly-jobs/{id}/anomalies/
        """
        job = self.get_object()
        anomalies = job.anomalies.all()

        # Optional filtering
        anomaly_type = request.query_params.get('anomaly_type')
        if anomaly_type:
            anomalies = anomalies.filter(anomaly_type=anomaly_type)

        severity = request.query_params.get('severity')
        if severity:
            anomalies = anomalies.filter(severity=severity)

        serializer = DetectedAnomalySerializer(anomalies, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get statistics about anomaly detection.

        GET /api/anomaly-jobs/statistics/
        """
        project_id = request.query_params.get('project_id')

        queryset = AnomalyJob.objects.all()
        if project_id:
            queryset = queryset.filter(project_id=project_id)

        # Calculate statistics
        total_jobs = queryset.count()
        completed_jobs = queryset.filter(status='completed').count()
        failed_jobs = queryset.filter(status='failed').count()
        total_anomalies = sum(job.total_anomalies for job in queryset)

        # Anomaly breakdown
        anomalies = DetectedAnomaly.objects.filter(
            job__in=queryset
        )

        severity_counts = {
            'critical': anomalies.filter(severity='critical').count(),
            'high': anomalies.filter(severity='high').count(),
            'medium': anomalies.filter(severity='medium').count(),
            'low': anomalies.filter(severity='low').count(),
        }

        type_counts = {}
        for anomaly_type in DetectedAnomaly.ANOMALY_TYPE_CHOICES:
            count = anomalies.filter(anomaly_type=anomaly_type[0]).count()
            if count > 0:
                type_counts[anomaly_type[0]] = count

        return Response({
            'total_jobs': total_jobs,
            'completed_jobs': completed_jobs,
            'failed_jobs': failed_jobs,
            'total_anomalies': total_anomalies,
            'severity_breakdown': severity_counts,
            'type_breakdown': type_counts,
        })


class DetectedAnomalyViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing detected anomalies."""

    queryset = DetectedAnomaly.objects.all()
    serializer_class = DetectedAnomalySerializer

    def get_queryset(self):
        """Get queryset with optional filtering."""
        queryset = DetectedAnomaly.objects.select_related('job').all()

        # Filter by project_id (through job)
        project_id = self.request.query_params.get('project_id')
        if project_id:
            queryset = queryset.filter(job__project_id=project_id)

        # Filter by anomaly_type
        anomaly_type = self.request.query_params.get('anomaly_type')
        if anomaly_type:
            queryset = queryset.filter(anomaly_type=anomaly_type)

        # Filter by severity
        severity = self.request.query_params.get('severity')
        if severity:
            queryset = queryset.filter(severity=severity)

        # Filter by date range
        start_date = self.request.query_params.get('start_date')
        if start_date:
            queryset = queryset.filter(timestamp__gte=start_date)

        end_date = self.request.query_params.get('end_date')
        if end_date:
            queryset = queryset.filter(timestamp__lte=end_date)

        return queryset

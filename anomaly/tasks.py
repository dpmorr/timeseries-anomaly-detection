"""Celery tasks for async anomaly detection."""

from celery import shared_task
from django.utils import timezone
from .models import AnomalyJob, DetectedAnomaly, TimeSeriesDataPoint
from .detectors import AnomalyDetectorEngine, generate_summary


@shared_task(bind=True, max_retries=3)
def detect_anomalies_async(self, job_id: str):
    """Asynchronously detect anomalies for a job.

    Args:
        job_id: UUID of the anomaly job

    Returns:
        Dictionary with job results
    """
    try:
        # Get job
        job = AnomalyJob.objects.get(id=job_id)

        # Update status
        job.status = 'processing'
        job.started_at = timezone.now()
        job.save()

        # Get data points
        data_points = job.data_points.all().order_by('timestamp')

        if not data_points.exists():
            raise ValueError("No data points found for job")

        # Convert to detector format
        detector_data = [
            {
                'timestamp': dp.timestamp,
                'value': dp.value,
                'label': dp.label
            }
            for dp in data_points
        ]

        # Run detection
        detector = AnomalyDetectorEngine(sensitivity=job.sensitivity)
        detected_anomalies = detector.detect(
            data_points=detector_data,
            metric_name=job.metric_name,
            project_id=job.project_id
        )

        # Store anomalies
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

        return {
            'job_id': str(job.id),
            'status': 'completed',
            'total_anomalies': job.total_anomalies
        }

    except AnomalyJob.DoesNotExist:
        return {
            'job_id': job_id,
            'status': 'failed',
            'error': 'Job not found'
        }

    except Exception as e:
        # Update job status
        try:
            job = AnomalyJob.objects.get(id=job_id)
            job.status = 'failed'
            job.error_message = str(e)
            job.completed_at = timezone.now()
            job.save()
        except:
            pass

        # Retry with exponential backoff
        raise self.retry(exc=e, countdown=60 * (2 ** self.request.retries))


@shared_task
def cleanup_old_jobs(days: int = 90):
    """Clean up old anomaly jobs.

    Args:
        days: Number of days to keep jobs

    Returns:
        Number of jobs deleted
    """
    from datetime import timedelta

    cutoff_date = timezone.now() - timedelta(days=days)

    # Delete old completed jobs
    deleted_count = AnomalyJob.objects.filter(
        status='completed',
        completed_at__lt=cutoff_date
    ).delete()[0]

    return deleted_count


@shared_task
def recalculate_job_summary(job_id: str):
    """Recalculate summary for a job.

    Args:
        job_id: UUID of the anomaly job

    Returns:
        Updated summary
    """
    try:
        job = AnomalyJob.objects.get(id=job_id)

        # Get anomalies
        anomalies = job.anomalies.all()

        # Convert to detector format
        from .detectors import AnomalyResult

        detector_anomalies = [
            AnomalyResult(
                timestamp=a.timestamp,
                anomaly_type=a.anomaly_type,
                severity=a.severity,
                actual_value=a.actual_value,
                expected_value=a.expected_value,
                deviation=a.deviation,
                confidence=a.confidence,
                description=a.description,
                recommendation=a.recommendation,
                detection_method=a.detection_method
            )
            for a in anomalies
        ]

        # Generate new summary
        job.summary = generate_summary(detector_anomalies)
        job.total_anomalies = anomalies.count()
        job.save()

        return job.summary

    except AnomalyJob.DoesNotExist:
        return None

"""Tests for anomaly detection service."""

import pytest
from django.test import TestCase
from django.utils import timezone
from datetime import timedelta
from rest_framework.test import APIClient
from rest_framework import status

from .models import AnomalyJob, DetectedAnomaly, TimeSeriesDataPoint
from .detectors import AnomalyDetectorEngine, generate_summary


class AnomalyJobModelTest(TestCase):
    """Test AnomalyJob model."""

    def test_create_anomaly_job(self):
        """Test creating an anomaly job."""
        job = AnomalyJob.objects.create(
            project_id='test-project',
            metric_name='cost',
            sensitivity=0.5
        )
        self.assertIsNotNone(job.id)
        self.assertEqual(job.status, 'pending')
        self.assertEqual(job.total_anomalies, 0)

    def test_anomaly_job_str(self):
        """Test string representation."""
        job = AnomalyJob.objects.create(
            project_id='test-project',
            metric_name='cost'
        )
        expected = f"AnomalyJob {job.id} - cost (pending)"
        self.assertEqual(str(job), expected)


class DetectedAnomalyModelTest(TestCase):
    """Test DetectedAnomaly model."""

    def setUp(self):
        """Set up test data."""
        self.job = AnomalyJob.objects.create(
            project_id='test-project',
            metric_name='cost'
        )

    def test_create_detected_anomaly(self):
        """Test creating a detected anomaly."""
        anomaly = DetectedAnomaly.objects.create(
            job=self.job,
            timestamp=timezone.now(),
            anomaly_type='cost_variance',
            severity='high',
            actual_value=150.0,
            expected_value=100.0,
            deviation=50.0,
            confidence=0.85,
            description='Test anomaly'
        )
        self.assertIsNotNone(anomaly.id)
        self.assertEqual(anomaly.anomaly_type, 'cost_variance')


class AnomalyDetectorEngineTest(TestCase):
    """Test AnomalyDetectorEngine."""

    def test_detector_initialization(self):
        """Test detector initialization."""
        detector = AnomalyDetectorEngine(sensitivity=0.7)
        self.assertEqual(detector.sensitivity, 0.7)
        self.assertEqual(len(detector.results), 0)

    def test_detect_with_empty_data(self):
        """Test detection with empty data."""
        detector = AnomalyDetectorEngine()
        results = detector.detect([], 'cost', 'project-123')
        self.assertEqual(len(results), 0)

    def test_detect_cost_variance(self):
        """Test cost variance detection."""
        detector = AnomalyDetectorEngine(sensitivity=0.5)

        # Create data with obvious anomaly
        base_time = timezone.now()
        data_points = [
            {'timestamp': base_time + timedelta(days=i), 'value': 100.0, 'label': ''}
            for i in range(10)
        ]
        # Add anomaly
        data_points.append({
            'timestamp': base_time + timedelta(days=10),
            'value': 500.0,  # 5x the normal value
            'label': ''
        })

        results = detector.detect(data_points, 'cost', 'project-123')

        # Should detect at least one anomaly
        self.assertGreater(len(results), 0)

    def test_calculate_severity(self):
        """Test severity calculation."""
        detector = AnomalyDetectorEngine()

        self.assertEqual(detector._calculate_severity(60), 'critical')
        self.assertEqual(detector._calculate_severity(30), 'high')
        self.assertEqual(detector._calculate_severity(15), 'medium')
        self.assertEqual(detector._calculate_severity(5), 'low')

    def test_generate_summary_empty(self):
        """Test summary generation with no anomalies."""
        summary = generate_summary([])
        self.assertIn('No anomalies detected', summary)

    def test_generate_summary_with_anomalies(self):
        """Test summary generation with anomalies."""
        from .detectors import AnomalyResult

        anomalies = [
            AnomalyResult(
                timestamp=timezone.now(),
                anomaly_type='cost_variance',
                severity='high',
                actual_value=150.0,
                expected_value=100.0,
                deviation=50.0,
                confidence=0.85,
                description='Test',
                recommendation='Test',
                detection_method='test'
            )
        ]

        summary = generate_summary(anomalies)
        self.assertIn('Detected 1 anomalies', summary)
        self.assertIn('High: 1', summary)


class AnomalyAPITest(TestCase):
    """Test Anomaly Detection API."""

    def setUp(self):
        """Set up test client."""
        self.client = APIClient()

    def test_detect_anomalies_endpoint(self):
        """Test anomaly detection endpoint."""
        base_time = timezone.now()
        data = {
            'project_id': 'test-project',
            'metric_name': 'cost',
            'data_points': [
                {
                    'timestamp': (base_time + timedelta(days=i)).isoformat(),
                    'value': 100.0 + i * 10
                }
                for i in range(5)
            ],
            'sensitivity': 0.5
        }

        response = self.client.post(
            '/api/anomaly-jobs/detect/',
            data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('job_id', response.data)
        self.assertIn('anomalies', response.data)
        self.assertIn('summary', response.data)

    def test_detect_anomalies_invalid_data(self):
        """Test detection with invalid data."""
        data = {
            'project_id': 'test-project',
            'metric_name': 'cost',
            'data_points': []  # Empty - should fail
        }

        response = self.client.post(
            '/api/anomaly-jobs/detect/',
            data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_list_jobs_endpoint(self):
        """Test listing jobs."""
        # Create a job first
        job = AnomalyJob.objects.create(
            project_id='test-project',
            metric_name='cost'
        )

        response = self.client.get('/api/anomaly-jobs/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreater(len(response.data['results']), 0)

    def test_get_job_detail(self):
        """Test getting job details."""
        job = AnomalyJob.objects.create(
            project_id='test-project',
            metric_name='cost'
        )

        response = self.client.get(f'/api/anomaly-jobs/{job.id}/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], str(job.id))

    def test_get_job_anomalies(self):
        """Test getting anomalies for a job."""
        job = AnomalyJob.objects.create(
            project_id='test-project',
            metric_name='cost'
        )

        # Create anomaly
        DetectedAnomaly.objects.create(
            job=job,
            timestamp=timezone.now(),
            anomaly_type='cost_variance',
            severity='high',
            actual_value=150.0,
            confidence=0.85,
            description='Test'
        )

        response = self.client.get(f'/api/anomaly-jobs/{job.id}/anomalies/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_statistics_endpoint(self):
        """Test statistics endpoint."""
        # Create some jobs
        for i in range(3):
            job = AnomalyJob.objects.create(
                project_id='test-project',
                metric_name='cost',
                status='completed'
            )
            DetectedAnomaly.objects.create(
                job=job,
                timestamp=timezone.now(),
                anomaly_type='cost_variance',
                severity='high',
                actual_value=150.0,
                confidence=0.85,
                description='Test'
            )

        response = self.client.get('/api/anomaly-jobs/statistics/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('total_jobs', response.data)
        self.assertIn('total_anomalies', response.data)
        self.assertIn('severity_breakdown', response.data)

    def test_filter_jobs_by_project(self):
        """Test filtering jobs by project ID."""
        AnomalyJob.objects.create(
            project_id='project-1',
            metric_name='cost'
        )
        AnomalyJob.objects.create(
            project_id='project-2',
            metric_name='cost'
        )

        response = self.client.get('/api/anomaly-jobs/?project_id=project-1')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for job in response.data['results']:
            self.assertEqual(job['project_id'], 'project-1')

    def test_filter_anomalies(self):
        """Test filtering anomalies."""
        job = AnomalyJob.objects.create(
            project_id='test-project',
            metric_name='cost'
        )

        DetectedAnomaly.objects.create(
            job=job,
            timestamp=timezone.now(),
            anomaly_type='cost_variance',
            severity='high',
            actual_value=150.0,
            confidence=0.85,
            description='Test'
        )

        DetectedAnomaly.objects.create(
            job=job,
            timestamp=timezone.now(),
            anomaly_type='schedule_slippage',
            severity='low',
            actual_value=50.0,
            confidence=0.70,
            description='Test'
        )

        # Filter by severity
        response = self.client.get('/api/anomalies/?severity=high')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

        # Filter by type
        response = self.client.get('/api/anomalies/?anomaly_type=schedule_slippage')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

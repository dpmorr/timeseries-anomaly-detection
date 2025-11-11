"""Models for anomaly detection service."""

from django.db import models
from django.contrib.postgres.fields import ArrayField
import uuid


class AnomalyJob(models.Model):
    """A job for detecting anomalies in time-series data."""

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project_id = models.CharField(max_length=255, db_index=True)
    metric_name = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    # Detection parameters
    detection_methods = ArrayField(
        models.CharField(max_length=50),
        default=list,
        blank=True
    )
    sensitivity = models.FloatField(default=0.5)

    # Results summary
    total_anomalies = models.IntegerField(default=0)
    summary = models.TextField(blank=True)
    error_message = models.TextField(blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'anomaly_jobs'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['project_id', '-created_at']),
            models.Index(fields=['status', '-created_at']),
        ]

    def __str__(self):
        return f"AnomalyJob {self.id} - {self.metric_name} ({self.status})"


class DetectedAnomaly(models.Model):
    """A detected anomaly in time-series data."""

    ANOMALY_TYPE_CHOICES = [
        ('cost_variance', 'Cost Variance'),
        ('schedule_slippage', 'Schedule Slippage'),
        ('milestone_conflict', 'Milestone Conflict'),
        ('scope_mismatch', 'Scope Mismatch'),
        ('budget_overrun', 'Budget Overrun'),
        ('resource_allocation', 'Resource Allocation'),
        ('quality_deviation', 'Quality Deviation'),
        ('risk_escalation', 'Risk Escalation'),
        ('compliance_issue', 'Compliance Issue'),
        ('stakeholder_conflict', 'Stakeholder Conflict'),
    ]

    SEVERITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    job = models.ForeignKey(
        AnomalyJob,
        on_delete=models.CASCADE,
        related_name='anomalies'
    )

    # Anomaly details
    timestamp = models.DateTimeField(db_index=True)
    anomaly_type = models.CharField(max_length=50, choices=ANOMALY_TYPE_CHOICES)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES)

    # Values
    actual_value = models.FloatField()
    expected_value = models.FloatField(null=True, blank=True)
    deviation = models.FloatField(null=True, blank=True)
    confidence = models.FloatField()

    # Context
    description = models.TextField()
    recommendation = models.TextField(blank=True)
    detection_method = models.CharField(max_length=50, blank=True)

    # Related data
    metadata = models.JSONField(default=dict, blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'detected_anomalies'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['job', '-timestamp']),
            models.Index(fields=['anomaly_type', '-timestamp']),
            models.Index(fields=['severity', '-timestamp']),
        ]

    def __str__(self):
        return f"Anomaly {self.id} - {self.anomaly_type} ({self.severity})"


class TimeSeriesDataPoint(models.Model):
    """A data point in time-series data for anomaly detection."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    job = models.ForeignKey(
        AnomalyJob,
        on_delete=models.CASCADE,
        related_name='data_points'
    )
    timestamp = models.DateTimeField(db_index=True)
    value = models.FloatField()
    label = models.CharField(max_length=255, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'timeseries_datapoints'
        ordering = ['timestamp']
        unique_together = ['job', 'timestamp']
        indexes = [
            models.Index(fields=['job', 'timestamp']),
        ]

    def __str__(self):
        return f"DataPoint {self.timestamp} = {self.value}"

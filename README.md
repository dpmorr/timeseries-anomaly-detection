# Anomaly Detection Service

## Overview

Time-series anomaly detection service implementing ADTK (Anomaly Detection Toolkit) with 30+ detection rules for monitoring business metrics, operational data, and performance indicators.

## Technical Specification

### Detection Methods

The service implements multiple statistical and machine learning-based detection algorithms:

#### ADTK-Based Methods
- Level shift detection
- Volatility shift detection
- Persistence anomaly detection
- Seasonal anomaly detection
- Autoregression anomaly detection
- Threshold violation detection
- Quantile anomaly detection
- IQR (Interquartile Range) anomaly detection

#### Custom Detection Rules

1. **Metric Variance** - Statistical z-score analysis for detecting unusual metric deviations
2. **Timeline Deviation** - Velocity and stagnation detection for progress tracking
3. **Target Conflicts** - Oscillation detection for conflicting goals or objectives
4. **Threshold Violations** - Cumulative tracking for boundary breaches
5. **Resource Allocation** - Efficiency analysis for utilization patterns
6. **Performance Deviations** - Variance analysis for quality and performance metrics
7. **Risk Escalations** - Acceleration analysis for rapid changes or volatility
8. **Compliance Issues** - Bounds checking for regulatory or policy violations
9. **Priority Conflicts** - Direction change analysis for competing objectives
10. **Level Shifts** - ADTK level shift detector for baseline changes
11. **Volatility Shifts** - ADTK volatility detector for variance changes
12. **Persistence** - ADTK persistence detector for unusual stability
13. **Seasonal Anomalies** - ADTK seasonal detector for cyclical pattern violations
14. **Autoregression** - ADTK autoregression detector for time-series prediction deviations
15. **Threshold Violations** - ADTK threshold detector for hard limit breaches
16. **Quantile Anomalies** - ADTK quantile detector for distribution outliers
17. **IQR Anomalies** - ADTK IQR detector for interquartile range violations
18-30. **Additional custom rules** for domain-specific patterns and behaviors

### Anomaly Classification

#### Types

- `metric_variance` - Unexpected metric changes or deviations
- `timeline_deviation` - Timeline delays, progress stagnation, or acceleration
- `target_conflict` - Conflicting target or goal requirements
- `trend_shift` - Significant trend direction changes
- `threshold_violation` - Values exceeding defined boundaries
- `resource_allocation` - Resource inefficiency or over-allocation
- `performance_deviation` - Performance inconsistencies or quality issues
- `risk_escalation` - Rapid risk or volatility increases
- `compliance_issue` - Compliance violations or boundary breaches
- `priority_conflict` - Conflicting priorities or objectives

#### Severity Levels

- `critical` - >= 50% deviation, immediate action required
- `high` - 25-50% deviation, urgent attention needed
- `medium` - 10-25% deviation, monitoring required
- `low` - < 10% deviation, informational

### System Components

- PostgreSQL database for anomaly result persistence
- RESTful API implemented with Django REST Framework
- Configurable sensitivity parameter (0.0 to 1.0)
- Automated recommendation generation for detected anomalies

## Application Domains

The detection algorithms can be applied to various metric types:

### SaaS & Technology
- User engagement metrics (DAU, MAU, retention rates)
- API response times and error rates
- Traffic patterns and load characteristics
- Subscription churn rates

### E-commerce & Retail
- Sales volume patterns
- Conversion rate changes
- Inventory turnover rates
- Customer acquisition costs

### Finance & Banking
- Transaction volumes and patterns
- Account activity metrics
- Revenue and expense variance
- Payment processing throughput

### Operations & Manufacturing
- Production output and efficiency
- Equipment performance metrics
- Quality control measurements
- Supply chain throughput

### IT & DevOps
- System performance metrics (CPU, memory, disk I/O)
- Application uptime and availability
- Error rates and log patterns
- Infrastructure cost metrics

### Marketing & Analytics
- Campaign performance metrics
- Click-through rates
- Cost-per-acquisition
- Audience engagement metrics

### General Business Metrics
- Revenue and profit margins
- Customer satisfaction scores
- Employee productivity metrics
- Resource utilization efficiency

## Installation

```bash
cd services/anomaly
pip install -r requirements.txt
```

## Configuration

Create a `.env` file:

```env
DJANGO_SECRET_KEY=your-secret-key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1

POSTGRES_DB=anomaly_db
POSTGRES_USER=anomaly_user
POSTGRES_PASSWORD=changeme
POSTGRES_HOST=localhost
POSTGRES_PORT=5432

REDIS_URL=redis://localhost:6379/0
```

## Database Setup

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

## Running the Service

```bash
python manage.py runserver 8002
```

The API will be available at `http://localhost:8002/api/`

## API Reference

### Detect Anomalies

```http
POST /api/anomaly-jobs/detect/
Content-Type: application/json

{
  "entity_id": "entity-123",
  "metric_name": "revenue",
  "data_points": [
    {"timestamp": "2024-01-01T00:00:00Z", "value": 100000.0},
    {"timestamp": "2024-01-02T00:00:00Z", "value": 150000.0},
    {"timestamp": "2024-01-03T00:00:00Z", "value": 120000.0}
  ],
  "detection_methods": ["level_shift", "volatility_shift", "persist"],
  "sensitivity": 0.5
}
```

Response:
```json
{
  "job_id": "uuid",
  "entity_id": "entity-123",
  "metric_name": "revenue",
  "status": "completed",
  "total_anomalies": 5,
  "anomalies": [
    {
      "id": "uuid",
      "timestamp": "2024-01-02T00:00:00Z",
      "anomaly_type": "metric_variance",
      "severity": "high",
      "actual_value": 150000.0,
      "expected_value": 100000.0,
      "deviation": 50000.0,
      "confidence": 0.85,
      "description": "Metric variance detected: 50.0% deviation from expected value",
      "recommendation": "Investigate the cause of significant metric deviation and validate data accuracy.",
      "detection_method": "statistical_zscore"
    }
  ],
  "summary": "Detected 5 anomalies:\n- Critical: 1\n- High: 2\n- Medium: 2\n- Low: 0",
  "created_at": "2024-01-01T10:00:00Z",
  "completed_at": "2024-01-01T10:00:05Z"
}
```

### List Jobs

```http
GET /api/anomaly-jobs/?entity_id=entity-123&status=completed
```

### Get Job Details

```http
GET /api/anomaly-jobs/{job_id}/
```

### Get Job Anomalies

```http
GET /api/anomaly-jobs/{job_id}/anomalies/?severity=high&anomaly_type=metric_variance
```

### Get Statistics

```http
GET /api/anomaly-jobs/statistics/?entity_id=entity-123
```

Response:
```json
{
  "total_jobs": 10,
  "completed_jobs": 9,
  "failed_jobs": 1,
  "total_anomalies": 45,
  "severity_breakdown": {
    "critical": 5,
    "high": 12,
    "medium": 20,
    "low": 8
  },
  "type_breakdown": {
    "metric_variance": 15,
    "timeline_deviation": 10,
    "threshold_violation": 8,
    "performance_deviation": 7,
    "risk_escalation": 5
  }
}
```

### List All Anomalies

```http
GET /api/anomalies/?entity_id=entity-123&severity=critical&start_date=2024-01-01
```

## Data Models

### AnomalyJob

- `id` - UUID primary key
- `entity_id` - External entity identifier
- `metric_name` - Name of monitored metric
- `status` - Job execution status
- `total_anomalies` - Count of detected anomalies
- `summary` - Textual summary of findings
- `created_at` - Job creation timestamp
- `completed_at` - Job completion timestamp

### DetectedAnomaly

- `id` - UUID primary key
- `job` - Foreign key to AnomalyJob
- `timestamp` - Timestamp of anomalous data point
- `anomaly_type` - Classification of anomaly
- `severity` - Severity level
- `actual_value` - Measured value
- `expected_value` - Expected value
- `deviation` - Absolute deviation
- `confidence` - Detection confidence score (0.0-1.0)
- `description` - Human-readable description
- `recommendation` - Automated recommendation
- `detection_method` - Method used for detection

## Shared Schemas

The service uses shared Pydantic schemas from `/shared/schemas.py`:

- `AnomalyType` - Enumeration of anomaly types
- `SeverityLevel` - Severity level enumeration
- `TimeSeriesDataPoint` - Time-series data point schema
- `AnomalyDetectionRequest` - Request schema
- `AnomalyDetection` - Individual anomaly schema
- `AnomalyDetectionResponse` - Response schema

## Development

Run tests:
```bash
pytest
```

Run with coverage:
```bash
pytest --cov=anomaly --cov-report=html
```

Format code:
```bash
black .
isort .
flake8
```

## Admin Interface

Access the Django admin at `http://localhost:8002/admin/` to view:
- Anomaly Jobs
- Detected Anomalies
- Time-Series Data Points

## Architecture

```
services/anomaly/
├── config/
│   ├── __init__.py
│   ├── settings.py      # Django settings
│   ├── urls.py          # Main URL routing
│   ├── wsgi.py          # WSGI application
│   └── asgi.py          # ASGI application
├── anomaly/
│   ├── __init__.py
│   ├── models.py        # AnomalyJob, DetectedAnomaly models
│   ├── views.py         # DRF ViewSet for API
│   ├── serializers.py   # DRF serializers
│   ├── detectors.py     # ADTK-based detection engine
│   ├── urls.py          # App URLs
│   ├── admin.py         # Django admin
│   └── apps.py          # App config
├── manage.py            # Django management script
└── requirements.txt     # Python dependencies
```

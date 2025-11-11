# Anomaly Detection API Examples

## Table of Contents
- [Detect Anomalies](#detect-anomalies)
- [List Jobs](#list-jobs)
- [Get Job Details](#get-job-details)
- [Get Job Anomalies](#get-job-anomalies)
- [Get Statistics](#get-statistics)
- [List All Anomalies](#list-all-anomalies)
- [Filter Examples](#filter-examples)

## Detect Anomalies

Detect anomalies in time-series data.

### Request

```bash
curl -X POST http://localhost:8002/api/anomaly-jobs/detect/ \
  -H "Content-Type: application/json" \
  -d '{
    "project_id": "project-123",
    "metric_name": "cost",
    "data_points": [
      {"timestamp": "2024-01-01T00:00:00Z", "value": 100.0},
      {"timestamp": "2024-01-02T00:00:00Z", "value": 105.0},
      {"timestamp": "2024-01-03T00:00:00Z", "value": 110.0},
      {"timestamp": "2024-01-04T00:00:00Z", "value": 250.0},
      {"timestamp": "2024-01-05T00:00:00Z", "value": 115.0}
    ],
    "detection_methods": ["level_shift", "volatility_shift", "persist"],
    "sensitivity": 0.5
  }'
```

### Response

```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "project_id": "project-123",
  "metric_name": "cost",
  "status": "completed",
  "total_anomalies": 3,
  "anomalies": [
    {
      "id": "660e8400-e29b-41d4-a716-446655440001",
      "timestamp": "2024-01-04T00:00:00Z",
      "anomaly_type": "cost_variance",
      "severity": "critical",
      "actual_value": 250.0,
      "expected_value": 110.0,
      "deviation": 127.27,
      "confidence": 0.95,
      "description": "Cost variance detected: 127.3% deviation from expected value",
      "recommendation": "URGENT: Conduct immediate cost audit. Freeze non-essential spending and escalate to executive team.",
      "detection_method": "statistical_zscore",
      "metadata": {},
      "created_at": "2024-01-04T10:00:00Z"
    }
  ],
  "summary": "Detected 3 anomalies:\n- Critical: 1\n- High: 1\n- Medium: 1\n- Low: 0\n\nTop anomaly types:\n- Cost Variance: 2\n- Risk Escalation: 1",
  "created_at": "2024-01-04T10:00:00Z",
  "completed_at": "2024-01-04T10:00:02Z"
}
```

## List Jobs

List all anomaly detection jobs with optional filtering.

### Request

```bash
# List all jobs
curl http://localhost:8002/api/anomaly-jobs/

# Filter by project
curl "http://localhost:8002/api/anomaly-jobs/?project_id=project-123"

# Filter by status
curl "http://localhost:8002/api/anomaly-jobs/?status=completed"

# Combined filters
curl "http://localhost:8002/api/anomaly-jobs/?project_id=project-123&status=completed"
```

### Response

```json
{
  "count": 10,
  "next": "http://localhost:8002/api/anomaly-jobs/?page=2",
  "previous": null,
  "results": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "project_id": "project-123",
      "metric_name": "cost",
      "status": "completed",
      "total_anomalies": 3,
      "created_at": "2024-01-04T10:00:00Z",
      "updated_at": "2024-01-04T10:00:02Z",
      "completed_at": "2024-01-04T10:00:02Z"
    }
  ]
}
```

## Get Job Details

Get detailed information about a specific job.

### Request

```bash
curl http://localhost:8002/api/anomaly-jobs/550e8400-e29b-41d4-a716-446655440000/
```

### Response

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "project_id": "project-123",
  "metric_name": "cost",
  "status": "completed",
  "detection_methods": ["level_shift", "volatility_shift", "persist"],
  "sensitivity": 0.5,
  "total_anomalies": 3,
  "summary": "Detected 3 anomalies...",
  "error_message": "",
  "created_at": "2024-01-04T10:00:00Z",
  "updated_at": "2024-01-04T10:00:02Z",
  "started_at": "2024-01-04T10:00:00Z",
  "completed_at": "2024-01-04T10:00:02Z",
  "anomalies": [...],
  "data_points": [...]
}
```

## Get Job Anomalies

Get all anomalies for a specific job.

### Request

```bash
# Get all anomalies for a job
curl http://localhost:8002/api/anomaly-jobs/550e8400-e29b-41d4-a716-446655440000/anomalies/

# Filter by severity
curl "http://localhost:8002/api/anomaly-jobs/550e8400-e29b-41d4-a716-446655440000/anomalies/?severity=high"

# Filter by type
curl "http://localhost:8002/api/anomaly-jobs/550e8400-e29b-41d4-a716-446655440000/anomalies/?anomaly_type=cost_variance"
```

### Response

```json
[
  {
    "id": "660e8400-e29b-41d4-a716-446655440001",
    "timestamp": "2024-01-04T00:00:00Z",
    "anomaly_type": "cost_variance",
    "severity": "critical",
    "actual_value": 250.0,
    "expected_value": 110.0,
    "deviation": 127.27,
    "confidence": 0.95,
    "description": "Cost variance detected: 127.3% deviation from expected value",
    "recommendation": "URGENT: Conduct immediate cost audit.",
    "detection_method": "statistical_zscore",
    "metadata": {},
    "created_at": "2024-01-04T10:00:00Z"
  }
]
```

## Get Statistics

Get aggregated statistics about anomaly detection.

### Request

```bash
# Overall statistics
curl http://localhost:8002/api/anomaly-jobs/statistics/

# Statistics for specific project
curl "http://localhost:8002/api/anomaly-jobs/statistics/?project_id=project-123"
```

### Response

```json
{
  "total_jobs": 25,
  "completed_jobs": 23,
  "failed_jobs": 2,
  "total_anomalies": 87,
  "severity_breakdown": {
    "critical": 10,
    "high": 25,
    "medium": 35,
    "low": 17
  },
  "type_breakdown": {
    "cost_variance": 30,
    "schedule_slippage": 20,
    "budget_overrun": 15,
    "quality_deviation": 12,
    "risk_escalation": 10
  }
}
```

## List All Anomalies

List all detected anomalies across all jobs.

### Request

```bash
# List all anomalies
curl http://localhost:8002/api/anomalies/

# Filter by project
curl "http://localhost:8002/api/anomalies/?project_id=project-123"

# Filter by severity
curl "http://localhost:8002/api/anomalies/?severity=critical"

# Filter by type
curl "http://localhost:8002/api/anomalies/?anomaly_type=cost_variance"

# Filter by date range
curl "http://localhost:8002/api/anomalies/?start_date=2024-01-01&end_date=2024-01-31"

# Combined filters
curl "http://localhost:8002/api/anomalies/?project_id=project-123&severity=high&anomaly_type=cost_variance"
```

### Response

```json
{
  "count": 50,
  "next": "http://localhost:8002/api/anomalies/?page=2",
  "previous": null,
  "results": [
    {
      "id": "660e8400-e29b-41d4-a716-446655440001",
      "timestamp": "2024-01-04T00:00:00Z",
      "anomaly_type": "cost_variance",
      "severity": "critical",
      "actual_value": 250.0,
      "expected_value": 110.0,
      "deviation": 127.27,
      "confidence": 0.95,
      "description": "Cost variance detected: 127.3% deviation from expected value",
      "recommendation": "URGENT: Conduct immediate cost audit.",
      "detection_method": "statistical_zscore",
      "metadata": {},
      "created_at": "2024-01-04T10:00:00Z"
    }
  ]
}
```

## Filter Examples

### Cost Analysis

Detect cost anomalies:

```bash
curl -X POST http://localhost:8002/api/anomaly-jobs/detect/ \
  -H "Content-Type: application/json" \
  -d '{
    "project_id": "project-456",
    "metric_name": "weekly_costs",
    "data_points": [
      {"timestamp": "2024-01-01T00:00:00Z", "value": 10000, "label": "Week 1"},
      {"timestamp": "2024-01-08T00:00:00Z", "value": 11000, "label": "Week 2"},
      {"timestamp": "2024-01-15T00:00:00Z", "value": 10500, "label": "Week 3"},
      {"timestamp": "2024-01-22T00:00:00Z", "value": 25000, "label": "Week 4"},
      {"timestamp": "2024-01-29T00:00:00Z", "value": 11200, "label": "Week 5"}
    ],
    "sensitivity": 0.7
  }'
```

### Schedule Analysis

Detect schedule slippage:

```bash
curl -X POST http://localhost:8002/api/anomaly-jobs/detect/ \
  -H "Content-Type: application/json" \
  -d '{
    "project_id": "project-789",
    "metric_name": "completion_percentage",
    "data_points": [
      {"timestamp": "2024-01-01T00:00:00Z", "value": 10.0},
      {"timestamp": "2024-01-02T00:00:00Z", "value": 15.0},
      {"timestamp": "2024-01-03T00:00:00Z", "value": 15.1},
      {"timestamp": "2024-01-04T00:00:00Z", "value": 15.2},
      {"timestamp": "2024-01-05T00:00:00Z", "value": 15.2}
    ],
    "detection_methods": ["persist", "level_shift"],
    "sensitivity": 0.6
  }'
```

### Resource Analysis

Detect resource allocation issues:

```bash
curl -X POST http://localhost:8002/api/anomaly-jobs/detect/ \
  -H "Content-Type: application/json" \
  -d '{
    "project_id": "project-101",
    "metric_name": "resource_utilization",
    "data_points": [
      {"timestamp": "2024-01-01T00:00:00Z", "value": 75.0},
      {"timestamp": "2024-01-02T00:00:00Z", "value": 80.0},
      {"timestamp": "2024-01-03T00:00:00Z", "value": 150.0},
      {"timestamp": "2024-01-04T00:00:00Z", "value": 78.0}
    ],
    "sensitivity": 0.5
  }'
```

### High Sensitivity Detection

Use high sensitivity for early warning:

```bash
curl -X POST http://localhost:8002/api/anomaly-jobs/detect/ \
  -H "Content-Type: application/json" \
  -d '{
    "project_id": "project-202",
    "metric_name": "quality_score",
    "data_points": [
      {"timestamp": "2024-01-01T00:00:00Z", "value": 95.0},
      {"timestamp": "2024-01-02T00:00:00Z", "value": 93.0},
      {"timestamp": "2024-01-03T00:00:00Z", "value": 91.0},
      {"timestamp": "2024-01-04T00:00:00Z", "value": 89.0}
    ],
    "sensitivity": 0.9
  }'
```

## Error Responses

### 400 Bad Request

Invalid data:

```json
{
  "data_points": [
    "At least 2 data points are required for anomaly detection."
  ]
}
```

### 404 Not Found

Job not found:

```json
{
  "detail": "Not found."
}
```

### 500 Internal Server Error

Detection failed:

```json
{
  "error": "Anomaly detection failed: Invalid data format"
}
```

## Python Client Example

```python
import requests
from datetime import datetime, timedelta

# API base URL
BASE_URL = "http://localhost:8002/api"

# Prepare data
base_time = datetime.now()
data_points = [
    {
        "timestamp": (base_time + timedelta(days=i)).isoformat(),
        "value": 100.0 + i * 10
    }
    for i in range(10)
]

# Add anomaly
data_points[7]["value"] = 500.0

# Detect anomalies
response = requests.post(
    f"{BASE_URL}/anomaly-jobs/detect/",
    json={
        "project_id": "my-project",
        "metric_name": "cost",
        "data_points": data_points,
        "sensitivity": 0.5
    }
)

if response.status_code == 201:
    result = response.json()
    print(f"Job ID: {result['job_id']}")
    print(f"Total Anomalies: {result['total_anomalies']}")
    print(f"\nSummary:\n{result['summary']}")

    # Print each anomaly
    for anomaly in result['anomalies']:
        print(f"\n{anomaly['anomaly_type']} - {anomaly['severity']}")
        print(f"  {anomaly['description']}")
        print(f"  Recommendation: {anomaly['recommendation']}")
else:
    print(f"Error: {response.status_code}")
    print(response.json())
```

## JavaScript/TypeScript Client Example

```typescript
interface DataPoint {
  timestamp: string;
  value: number;
  label?: string;
}

interface AnomalyDetectionRequest {
  project_id: string;
  metric_name: string;
  data_points: DataPoint[];
  detection_methods?: string[];
  sensitivity?: number;
}

async function detectAnomalies(request: AnomalyDetectionRequest) {
  const response = await fetch('http://localhost:8002/api/anomaly-jobs/detect/', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(request),
  });

  if (!response.ok) {
    throw new Error(`HTTP error! status: ${response.status}`);
  }

  return await response.json();
}

// Usage
const dataPoints: DataPoint[] = [
  { timestamp: '2024-01-01T00:00:00Z', value: 100 },
  { timestamp: '2024-01-02T00:00:00Z', value: 105 },
  { timestamp: '2024-01-03T00:00:00Z', value: 250 }, // Anomaly
  { timestamp: '2024-01-04T00:00:00Z', value: 110 },
];

detectAnomalies({
  project_id: 'project-123',
  metric_name: 'cost',
  data_points: dataPoints,
  sensitivity: 0.5,
})
  .then(result => {
    console.log('Job ID:', result.job_id);
    console.log('Total Anomalies:', result.total_anomalies);
    console.log('Summary:', result.summary);
  })
  .catch(error => {
    console.error('Error:', error);
  });
```

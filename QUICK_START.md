# Quick Start Guide

Get the Anomaly Detection Service running in 5 minutes.

## Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Redis 7+

Or just Docker.

## Option 1: Docker (Fastest)

```bash
cd services/anomaly
docker-compose up -d
```

That's it! The service is now running at http://localhost:8002/api/

## Option 2: Local Development

### 1. Setup

```bash
cd services/anomaly
chmod +x setup.sh
./setup.sh
```

### 2. Start Services

```bash
# Terminal 1: Django
source venv/bin/activate
python manage.py runserver 8002

# Terminal 2: Celery (optional)
source venv/bin/activate
celery -A config worker -l info
```

## First API Call

### Detect Anomalies

```bash
curl -X POST http://localhost:8002/api/anomaly-jobs/detect/ \
  -H "Content-Type: application/json" \
  -d '{
    "project_id": "test-project",
    "metric_name": "cost",
    "data_points": [
      {"timestamp": "2024-01-01T00:00:00Z", "value": 100},
      {"timestamp": "2024-01-02T00:00:00Z", "value": 105},
      {"timestamp": "2024-01-03T00:00:00Z", "value": 300},
      {"timestamp": "2024-01-04T00:00:00Z", "value": 110}
    ],
    "sensitivity": 0.5
  }'
```

### Response

```json
{
  "job_id": "550e8400-...",
  "total_anomalies": 2,
  "anomalies": [
    {
      "timestamp": "2024-01-03T00:00:00Z",
      "anomaly_type": "cost_variance",
      "severity": "critical",
      "actual_value": 300.0,
      "confidence": 0.95,
      "description": "Cost variance detected: 185.7% deviation",
      "recommendation": "URGENT: Conduct immediate cost audit."
    }
  ],
  "summary": "Detected 2 anomalies..."
}
```

## Common Use Cases

### 1. Monitor Project Costs

```python
import requests

data = {
    "project_id": "project-123",
    "metric_name": "weekly_costs",
    "data_points": [
        {"timestamp": "2024-01-01T00:00:00Z", "value": 10000},
        {"timestamp": "2024-01-08T00:00:00Z", "value": 11000},
        {"timestamp": "2024-01-15T00:00:00Z", "value": 25000},  # Anomaly!
    ],
    "sensitivity": 0.6
}

response = requests.post("http://localhost:8002/api/anomaly-jobs/detect/", json=data)
print(response.json())
```

### 2. Track Schedule Progress

```python
data = {
    "project_id": "project-456",
    "metric_name": "completion_percentage",
    "data_points": [
        {"timestamp": "2024-01-01T00:00:00Z", "value": 10},
        {"timestamp": "2024-01-02T00:00:00Z", "value": 15},
        {"timestamp": "2024-01-03T00:00:00Z", "value": 15},  # Stagnation
        {"timestamp": "2024-01-04T00:00:00Z", "value": 15},
    ],
    "detection_methods": ["persist", "level_shift"],
    "sensitivity": 0.7
}
```

### 3. Monitor Resource Utilization

```python
data = {
    "project_id": "project-789",
    "metric_name": "resource_utilization",
    "data_points": [
        {"timestamp": "2024-01-01T00:00:00Z", "value": 75},
        {"timestamp": "2024-01-02T00:00:00Z", "value": 150},  # Over-allocation!
    ],
    "sensitivity": 0.5
}
```

## Next Steps

1. **Explore the API**: See [API_EXAMPLES.md](API_EXAMPLES.md)
2. **Understand Detection Rules**: See [DETECTION_RULES.md](DETECTION_RULES.md)
3. **Deploy to Production**: See [DEPLOYMENT.md](DEPLOYMENT.md)
4. **View Admin Interface**: http://localhost:8002/admin/

## Need Help?

- Check the logs: `docker-compose logs -f web`
- Read the full docs: [README.md](README.md)
- Run tests: `pytest`

## Key Endpoints

- **Detect**: `POST /api/anomaly-jobs/detect/`
- **List Jobs**: `GET /api/anomaly-jobs/`
- **Job Details**: `GET /api/anomaly-jobs/{id}/`
- **Statistics**: `GET /api/anomaly-jobs/statistics/`
- **All Anomalies**: `GET /api/anomalies/`

## Configuration

Edit `.env` file:

```env
DJANGO_SECRET_KEY=your-secret-key
POSTGRES_DB=propclaim_anomaly
POSTGRES_USER=propclaim
POSTGRES_PASSWORD=changeme
REDIS_URL=redis://localhost:6379/0
```

## Troubleshooting

### Database Connection Error
```bash
# Check PostgreSQL is running
pg_isready -h localhost -p 5432
```

### Redis Connection Error
```bash
# Check Redis is running
redis-cli ping
```

### Port Already in Use
```bash
# Change port in docker-compose.yml
ports:
  - "8003:8000"  # Instead of 8002:8000
```

That's it! You're ready to detect anomalies.

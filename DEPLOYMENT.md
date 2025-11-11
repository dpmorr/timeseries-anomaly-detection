# Deployment Guide - Anomaly Detection Service

## Overview

This guide covers deploying the Anomaly Detection Service in various environments.

## Table of Contents

1. [Local Development](#local-development)
2. [Docker Deployment](#docker-deployment)
3. [Production Deployment](#production-deployment)
4. [Database Setup](#database-setup)
5. [Environment Variables](#environment-variables)
6. [Testing](#testing)
7. [Monitoring](#monitoring)
8. [Troubleshooting](#troubleshooting)

## Local Development

### Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Redis 7+

### Quick Start

1. **Clone and navigate to service:**
   ```bash
   cd services/anomaly
   ```

2. **Run setup script:**
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```

3. **Activate virtual environment:**
   ```bash
   source venv/bin/activate  # Linux/Mac
   # or
   venv\Scripts\activate  # Windows
   ```

4. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

5. **Start services:**
   ```bash
   # Terminal 1: Django server
   python manage.py runserver 8002

   # Terminal 2: Celery worker (optional)
   celery -A config worker -l info
   ```

6. **Access the service:**
   - API: http://localhost:8002/api/
   - Admin: http://localhost:8002/admin/

## Docker Deployment

### Using Docker Compose (Recommended)

1. **Build and start all services:**
   ```bash
   docker-compose up -d
   ```

2. **View logs:**
   ```bash
   docker-compose logs -f web
   ```

3. **Run migrations:**
   ```bash
   docker-compose exec web python manage.py migrate
   ```

4. **Create superuser:**
   ```bash
   docker-compose exec web python manage.py createsuperuser
   ```

5. **Stop services:**
   ```bash
   docker-compose down
   ```

### Using Docker Only

1. **Build image:**
   ```bash
   docker build -t anomaly-service .
   ```

2. **Run container:**
   ```bash
   docker run -d \
     -p 8002:8000 \
     -e POSTGRES_HOST=host.docker.internal \
     -e REDIS_URL=redis://host.docker.internal:6379/0 \
     --name anomaly-service \
     anomaly-service
   ```

## Production Deployment

### AWS Deployment

#### Using AWS ECS/Fargate

1. **Build and push Docker image:**
   ```bash
   aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

   docker build -t anomaly-service .
   docker tag anomaly-service:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/anomaly-service:latest
   docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/anomaly-service:latest
   ```

2. **Create ECS Task Definition:**
   ```json
   {
     "family": "anomaly-service",
     "networkMode": "awsvpc",
     "containerDefinitions": [
       {
         "name": "web",
         "image": "<account-id>.dkr.ecr.us-east-1.amazonaws.com/anomaly-service:latest",
         "portMappings": [
           {
             "containerPort": 8000,
             "protocol": "tcp"
           }
         ],
         "environment": [
           {"name": "DJANGO_SECRET_KEY", "value": "your-secret-key"},
           {"name": "POSTGRES_HOST", "value": "your-rds-endpoint"},
           {"name": "REDIS_URL", "value": "redis://your-elasticache:6379/0"}
         ],
         "logConfiguration": {
           "logDriver": "awslogs",
           "options": {
             "awslogs-group": "/ecs/anomaly-service",
             "awslogs-region": "us-east-1",
             "awslogs-stream-prefix": "ecs"
           }
         }
       }
     ],
     "requiresCompatibilities": ["FARGATE"],
     "cpu": "1024",
     "memory": "2048"
   }
   ```

3. **Deploy ECS Service:**
   ```bash
   aws ecs create-service \
     --cluster your-cluster \
     --service-name anomaly-service \
     --task-definition anomaly-service \
     --desired-count 2 \
     --launch-type FARGATE \
     --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx],securityGroups=[sg-xxx],assignPublicIp=ENABLED}"
   ```

#### Using AWS Elastic Beanstalk

1. **Install EB CLI:**
   ```bash
   pip install awsebcli
   ```

2. **Initialize EB application:**
   ```bash
   eb init -p docker anomaly-service
   ```

3. **Create environment:**
   ```bash
   eb create anomaly-production \
     --instance-type t3.medium \
     --envvars DJANGO_SECRET_KEY=xxx,POSTGRES_HOST=xxx
   ```

4. **Deploy:**
   ```bash
   eb deploy
   ```

### Kubernetes Deployment

1. **Create deployment YAML:**
   ```yaml
   # k8s-deployment.yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: anomaly-service
   spec:
     replicas: 3
     selector:
       matchLabels:
         app: anomaly-service
     template:
       metadata:
         labels:
           app: anomaly-service
       spec:
         containers:
         - name: web
           image: anomaly-service:latest
           ports:
           - containerPort: 8000
           env:
           - name: DJANGO_SECRET_KEY
             valueFrom:
               secretKeyRef:
                 name: anomaly-secrets
                 key: secret-key
           - name: POSTGRES_HOST
             value: postgres-service
           - name: REDIS_URL
             value: redis://redis-service:6379/0
           resources:
             requests:
               memory: "512Mi"
               cpu: "500m"
             limits:
               memory: "2Gi"
               cpu: "2000m"
   ---
   apiVersion: v1
   kind: Service
   metadata:
     name: anomaly-service
   spec:
     selector:
       app: anomaly-service
     ports:
     - port: 80
       targetPort: 8000
     type: LoadBalancer
   ```

2. **Deploy to Kubernetes:**
   ```bash
   kubectl apply -f k8s-deployment.yaml
   ```

### Heroku Deployment

1. **Create Heroku app:**
   ```bash
   heroku create anomaly-service-prod
   ```

2. **Add PostgreSQL and Redis:**
   ```bash
   heroku addons:create heroku-postgresql:standard-0
   heroku addons:create heroku-redis:premium-0
   ```

3. **Set environment variables:**
   ```bash
   heroku config:set DJANGO_SECRET_KEY=xxx
   heroku config:set DJANGO_DEBUG=False
   ```

4. **Deploy:**
   ```bash
   git push heroku main
   ```

5. **Run migrations:**
   ```bash
   heroku run python manage.py migrate
   heroku run python manage.py createsuperuser
   ```

## Database Setup

### PostgreSQL Configuration

1. **Create database:**
   ```sql
   CREATE DATABASE propclaim_anomaly;
   CREATE USER propclaim WITH PASSWORD 'changeme';
   GRANT ALL PRIVILEGES ON DATABASE propclaim_anomaly TO propclaim;
   ```

2. **Run migrations:**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

3. **Create indexes (if needed):**
   ```sql
   CREATE INDEX idx_anomaly_jobs_project ON anomaly_jobs(project_id);
   CREATE INDEX idx_detected_anomalies_timestamp ON detected_anomalies(timestamp);
   CREATE INDEX idx_detected_anomalies_severity ON detected_anomalies(severity);
   ```

### Database Backup

**Backup:**
```bash
pg_dump -h localhost -U propclaim propclaim_anomaly > backup.sql
```

**Restore:**
```bash
psql -h localhost -U propclaim propclaim_anomaly < backup.sql
```

## Environment Variables

### Required Variables

```env
DJANGO_SECRET_KEY=your-secret-key-here
POSTGRES_DB=propclaim_anomaly
POSTGRES_USER=propclaim
POSTGRES_PASSWORD=your-password
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
REDIS_URL=redis://localhost:6379/0
```

### Optional Variables

```env
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
ANOMALY_SENSITIVITY_DEFAULT=0.5
ANOMALY_CONFIDENCE_THRESHOLD=0.6
ANOMALY_LOOKBACK_WINDOW=30
```

### Security Best Practices

1. **Never commit .env files**
2. **Use secrets management:**
   - AWS Secrets Manager
   - HashiCorp Vault
   - Kubernetes Secrets
3. **Rotate secrets regularly**
4. **Use strong SECRET_KEY:**
   ```python
   from django.core.management.utils import get_random_secret_key
   print(get_random_secret_key())
   ```

## Testing

### Run Tests

```bash
# All tests
pytest

# With coverage
pytest --cov=anomaly --cov-report=html

# Specific test file
pytest anomaly/tests.py

# Specific test
pytest anomaly/tests.py::AnomalyAPITest::test_detect_anomalies_endpoint
```

### Load Testing

```bash
# Install locust
pip install locust

# Run load test
locust -f loadtest.py --host=http://localhost:8002
```

## Monitoring

### Health Check Endpoint

Add to `anomaly/views.py`:

```python
from rest_framework.decorators import api_view
from rest_framework.response import Response

@api_view(['GET'])
def health_check(request):
    """Health check endpoint."""
    return Response({'status': 'healthy'})
```

### Metrics

1. **Application metrics:**
   - Request count
   - Response times
   - Error rates
   - Anomaly detection rates

2. **Database metrics:**
   - Connection pool usage
   - Query performance
   - Table sizes

3. **Celery metrics:**
   - Queue length
   - Task success/failure rates
   - Worker availability

### Logging

Configure logging in `settings.py`:

```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': 'anomaly.log',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file'],
            'level': 'INFO',
            'propagate': True,
        },
        'anomaly': {
            'handlers': ['file'],
            'level': 'DEBUG',
            'propagate': True,
        },
    },
}
```

## Troubleshooting

### Common Issues

#### Database Connection Errors

```bash
# Check PostgreSQL is running
pg_isready -h localhost -p 5432

# Test connection
psql -h localhost -U propclaim -d propclaim_anomaly
```

#### Redis Connection Errors

```bash
# Check Redis is running
redis-cli ping

# Test connection
redis-cli -h localhost -p 6379
```

#### ADTK Import Errors

```bash
# Reinstall ADTK
pip uninstall adtk
pip install adtk==0.6.2
```

#### Migration Issues

```bash
# Reset migrations
python manage.py migrate anomaly zero
python manage.py migrate
```

### Performance Optimization

1. **Database optimization:**
   ```sql
   -- Analyze query performance
   EXPLAIN ANALYZE SELECT * FROM detected_anomalies WHERE job_id = 'xxx';

   -- Vacuum database
   VACUUM ANALYZE;
   ```

2. **Application optimization:**
   - Enable database connection pooling
   - Use select_related() and prefetch_related()
   - Implement caching with Redis
   - Use pagination for large result sets

3. **Celery optimization:**
   - Increase worker count
   - Use task priorities
   - Implement rate limiting

### Debug Mode

Enable detailed logging:

```python
# settings.py
DEBUG = True
LOGGING['loggers']['anomaly']['level'] = 'DEBUG'
```

### Support

For issues and questions:
- GitHub Issues: [repository]/issues
- Documentation: [repository]/wiki
- Email: support@example.com

## Maintenance

### Regular Tasks

1. **Clean up old jobs:**
   ```bash
   python manage.py shell
   >>> from anomaly.tasks import cleanup_old_jobs
   >>> cleanup_old_jobs.delay(days=90)
   ```

2. **Backup database daily:**
   ```bash
   0 2 * * * /usr/bin/pg_dump propclaim_anomaly > /backups/anomaly-$(date +\%Y\%m\%d).sql
   ```

3. **Monitor disk space:**
   ```bash
   df -h
   du -sh /var/lib/postgresql/data
   ```

4. **Update dependencies:**
   ```bash
   pip list --outdated
   pip install --upgrade -r requirements.txt
   ```

### Scaling

**Horizontal scaling:**
- Add more web instances
- Use load balancer (nginx, ALB, etc.)
- Scale Celery workers

**Vertical scaling:**
- Increase instance size
- Optimize database queries
- Add read replicas

### Security Updates

1. **Check for security updates:**
   ```bash
   pip-audit
   ```

2. **Update Django:**
   ```bash
   pip install --upgrade Django
   ```

3. **Run security checks:**
   ```bash
   python manage.py check --deploy
   ```

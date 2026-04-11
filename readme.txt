# Fog & Edge IoT Dashboard

A three-layer IoT application (Sensors → Fog Node → Cloud Backend) built with
Django. Mock sensors generate data for 5 sensor types. A fog node batches and
processes readings before dispatching to the cloud backend via HTTP or AWS SQS.

## Architecture

```
[Mock Sensors] ──▶ [Fog Node] ──▶ [Django Backend + Dashboard]
 (5 types)         (batch,           (ingest API, DB, charts)
                    anomaly detect)
                         │
                         ▼ (optional)
                    [AWS SQS Queue]
```

## Sensor Types

| Sensor        | Unit    | Interval |
|---------------|---------|----------|
| Temperature   | °C      | 2s       |
| Humidity      | %       | 3s       |
| Air Quality   | µg/m³   | 5s       |
| Light         | lux     | 2s       |
| Motion        | events  | 4s       |

## Running the project simply follow the instructions below

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run migrations
python manage.py migrate

# 3. Start the Django backend (terminal 1)
python manage.py runserver

# 4. Start sensors + fog node (terminal 2)
python run_sensors.py

# 5. Open http://127.0.0.1:8000 in your browser
```


## Environment Variables

| Variable          | Default                  | Description                         |
|-------------------|--------------------------|-------------------------------------|
| DISPATCH_MODE     | http                     | `http` or `sqs`                     |
| BACKEND_URL       | http://127.0.0.1:8000    | Backend URL (http mode)             |
| SQS_QUEUE_URL     | (empty)                  | AWS SQS queue URL (sqs mode)        |
| AWS_REGION        | eu-west-1                | AWS region                          |
| FOG_NODE_ID       | fog-node-01              | Identifier for this fog node        |
| FOG_BATCH_SIZE    | 5                        | Readings per batch                  |
| FOG_BATCH_TIMEOUT | 10                       | Max seconds before flushing a batch |
| DJANGO_DEBUG      | True                     | Django debug mode                   |

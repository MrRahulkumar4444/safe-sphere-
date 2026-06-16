# SafeSphere Deployment Guide

## Local Development (Current Setup)

### Prerequisites
- Python 3.10+
- pip packages: `flask`, `scikit-learn`, `joblib`, `cryptography`, `numpy`

### Quick Start
```bash
# 1. Navigate to project directory
cd safesphere

# 2. Install Python dependencies
pip install flask scikit-learn joblib cryptography numpy

# 3. Train the AI model (first time only)
python data/train_model.py

# 4. Start the development server
python app.py
```

Server runs at: **http://localhost:5000**

| Route              | Description                     |
|--------------------|---------------------------------|
| `/`                | Public complaint portal         |
| `/admin`           | Moderator dashboard             |
| `/api/docs`        | REST API documentation          |
| `/api/transparency-report` | Public transparency page |

---

## Production Deployment (Docker + Cloud)

### Directory Structure
```
safesphere/
├── app.py               # Flask entrypoint
├── ai_engine.py         # AI detection engine
├── db.py                # Database layer
├── data/
│   ├── train_model.py   # Model training script
│   ├── model.joblib     # Trained model artifact
│   └── safesphere.db    # SQLite database (swap for PostgreSQL in prod)
├── static/
│   ├── css/styles.css
│   └── js/portal.js, admin.js
├── templates/
│   ├── index.html, admin.html, api_docs.html
├── docs/                # Documentation
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

### requirements.txt
```
flask==3.1.3
scikit-learn==1.9.0
joblib==1.5.3
cryptography==48.0.0
numpy==2.4.6
gunicorn==21.2.0
psycopg2-binary==2.9.9    # For PostgreSQL in production
redis==5.0.1              # For task queues
```

### Dockerfile
```dockerfile
FROM python:3.13-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN python data/train_model.py

EXPOSE 5000
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

### docker-compose.yml
```yaml
version: "3.9"
services:
  web:
    build: .
    ports:
      - "5000:5000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/safesphere
      - REDIS_URL=redis://redis:6379
      - SECRET_KEY=your-production-secret-key
    depends_on:
      - db
      - redis
    volumes:
      - ./data/key.key:/app/data/key.key:ro

  db:
    image: postgres:16
    environment:
      POSTGRES_DB: safesphere
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
    volumes:
      - pgdata:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine

volumes:
  pgdata:
```

### Deploy
```bash
docker compose up --build -d
```

---

## Cloud Infrastructure (AWS / GCP)

### Recommended Architecture
```
Internet → Cloudflare (WAF + TLS 1.3)
         → AWS ALB (Load Balancer)
         → ECS Fargate (Flask containers, auto-scaled)
         → RDS PostgreSQL (encrypted at rest)
         → ElastiCache Redis (SLA queues)
         → S3 (evidence file storage, AES-256 SSE)
         → KMS (encryption key management)
         → CloudWatch + Grafana (monitoring)
```

### Environment Variables (Production)
| Variable         | Description                              |
|------------------|------------------------------------------|
| `DATABASE_URL`   | PostgreSQL connection string             |
| `REDIS_URL`      | Redis connection string                  |
| `KMS_KEY_ARN`    | AWS KMS key for PII encryption           |
| `S3_BUCKET`      | S3 bucket name for evidence files        |
| `SENDGRID_API_KEY` | Email notification API key            |
| `TWILIO_SID`     | Twilio SMS notification SID              |
| `SECRET_KEY`     | Flask session secret key                 |

---

## Monitoring & Alerts
- **Grafana + Prometheus** for: request latency, SLA breach rate, AI model prediction distribution
- **Sentry** for error tracking and exception alerting
- **Model drift alert:** Run `python data/train_model.py --eval-only` weekly; alert if F1 drops below 0.92

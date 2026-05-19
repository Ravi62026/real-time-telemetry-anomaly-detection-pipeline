# Real-Time Telemetry Anomaly Detection Pipeline

A production-grade, real-time machine learning system for detecting network anomalies in telemetry data. Built with FastAPI, PostgreSQL, scikit-learn, and async/event-driven architecture.

## 🎯 Overview

This project demonstrates enterprise-level backend engineering, ML systems design, and real-time data processing. It ingests network telemetry data, preprocesses it at scale, trains ML models for anomaly detection, and serves real-time predictions via REST APIs.

**Technology Stack:**
- **Backend**: FastAPI, Uvicorn, async/await
- **Database**: PostgreSQL, SQLAlchemy ORM
- **ML**: scikit-learn, pandas, NumPy
- **Streaming**: asyncio.Queue (Kafka-ready)
- **Containers**: Docker, Docker Compose
- **Logging**: Structured JSON logging
- **Code**: Python 3.11+

## 📋 Features

### Data Pipeline
- ✅ Load and merge multiple CSV files (CICIDS2017 dataset)
- ✅ Handle missing/infinite values
- ✅ Feature normalization (StandardScaler)
- ✅ Label encoding (BENIGN=0, ATTACK=1)
- ✅ Data quality validation

### ML Training
- ✅ RandomForest classifier for anomaly detection
- ✅ Automated train/test split (80/20)
- ✅ Hyperparameter tuning
- ✅ Comprehensive metrics (Accuracy, Precision, Recall, F1, ROC-AUC)
- ✅ Model serialization (Joblib)

### Real-Time Inference
- ✅ Async streaming simulator
- ✅ Event-driven architecture
- ✅ Batch inference with confidence scoring
- ✅ Sub-second latency

### API Services
- ✅ `/health` - Service health check
- ✅ `/api/predict` - Single prediction endpoint
- ✅ `/api/recent-anomalies` - Live anomaly feed
- ✅ `/api/metrics` - Model performance metrics
- ✅ `/api/traffic-stats` - Aggregated statistics

### Production Features
- ✅ Database persistence
- ✅ Structured logging
- ✅ Request tracing
- ✅ Error handling
- ✅ Configuration management
- ✅ Docker containerization

## 🏗️ Architecture

```
CSV Data → Preprocessing → Training → Model
                              ↓
                         Artifacts (model.pkl)
                              ↓
Streaming Simulator → Event Bus → Inference Service → PostgreSQL → FastAPI → REST APIs
```

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.11+ (for local development)
- PostgreSQL 15+ (if running locally without Docker)

### Using Docker (Recommended)

1. **Clone and setup:**
```bash
cd /Users/ravishankar/Desktop/anomaly/telemetry-anomaly-pipeline
cp .env.example .env
```

2. **Copy dataset to data/raw:**
```bash
cp /Users/ravishankar/Desktop/anomaly/MachineLearningCVE/*.csv data/raw/
```

3. **Start services:**
```bash
docker-compose up -d
```

4. **Check health:**
```bash
curl http://localhost:8000/health
```

### Local Development Setup

1. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Configure environment:**
```bash
cp .env.example .env
# Edit .env with your settings
```

4. **Initialize database:**
```bash
# Start PostgreSQL locally or use Docker: docker-compose up postgres
python scripts/train_model.py
```

5. **Run application:**
```bash
uvicorn src.app.main:app --reload --host 0.0.0.0 --port 8000
```

## 📊 Training the Model

Train an ML model on the dataset:

```bash
# Using Docker
docker-compose exec app python scripts/train_model.py

# Local development
python scripts/train_model.py
```

This will:
1. Load and merge all CSV files
2. Preprocess data (cleaning, normalization)
3. Train RandomForest model
4. Evaluate on test set
5. Save artifacts (model.pkl, scaler.pkl, feature_names.pkl)
6. Store metrics in database

## 🔮 Making Predictions

### Via REST API

```bash
curl -X POST http://localhost:8000/api/predict \
  -H "Content-Type: application/json" \
  -d '{
    "features": {
      "destination_port": 443,
      "flow_duration": 1024.5,
      "total_fwd_packets": 10,
      ...
    },
    "metadata": {"source": "network_monitor"}
  }'
```

### Response:
```json
{
  "prediction_id": "abc-123-def",
  "predicted_label": 0,
  "is_anomaly": false,
  "confidence_score": 0.92,
  "label_text": "BENIGN",
  "inference_time_ms": 2.34
}
```

## 📈 Monitoring & Metrics

### Get Model Metrics
```bash
curl http://localhost:8000/api/metrics?hours=24
```

### Get Recent Anomalies
```bash
curl http://localhost:8000/api/recent-anomalies?limit=100
```

### Get Traffic Statistics
```bash
curl http://localhost:8000/api/traffic-stats?hours=24
```

## 📁 Project Structure

```
telemetry-anomaly-pipeline/
├── src/
│   ├── app/                      # FastAPI backend
│   │   ├── api/                  # API routes
│   │   ├── models/               # SQLAlchemy models
│   │   ├── schemas/              # Pydantic schemas
│   │   ├── services/             # Business logic
│   │   ├── database/             # DB config
│   │   └── main.py               # FastAPI app
│   ├── ml/                       # ML pipeline
│   │   ├── preprocessing/        # Data loading, cleaning
│   │   ├── training/             # Model training
│   │   └── inference/            # Predictions
│   ├── pipeline/                 # Orchestration
│   ├── streaming/                # Event streaming
│   ├── config/                   # Configuration
│   └── common/                   # Utilities
├── scripts/
│   └── train_model.py            # Training CLI
├── docker/
│   ├── Dockerfile                # Container image
│   └── docker-compose.yml        # Service orchestration
├── data/
│   ├── raw/                      # Original CSVs
│   └── processed/                # Processed datasets
├── models/                       # Trained models
├── logs/                         # Application logs
├── requirements.txt              # Dependencies
├── .env.example                  # Configuration template
├── ARCHITECTURE.md               # Architecture docs
└── README.md                     # This file
```

## 🔧 Configuration

Edit `.env` to customize:

```bash
# Application
ENVIRONMENT=development
DEBUG=true

# Database
DATABASE_URL=postgresql+asyncpg://anomaly:anomaly@localhost:5432/telemetry_anomaly

# ML Training
N_ESTIMATORS=100
MAX_DEPTH=20
TRAIN_TEST_SPLIT=0.8

# Streaming
STREAMING_BATCH_SIZE=10
STREAMING_DELAY_MS=100
```

## 📊 Database Schema

### Tables
- **telemetry_events**: Raw network telemetry data
- **predictions**: ML model predictions
- **model_metrics**: Training metrics and performance
- **alerts**: Detected anomalies and alerts
- **pipeline_status**: System health and metrics

## 🧪 Running Tests

```bash
# Run all tests
pytest

# With coverage
pytest --cov=src tests/

# Specific test file
pytest tests/test_preprocessing.py
```

## 🐛 Troubleshooting

### Database Connection Issues
```bash
# Check PostgreSQL is running
docker-compose logs postgres

# Verify connection string in .env
psql postgresql://anomaly:anomaly@localhost:5432/telemetry_anomaly
```

### Model Not Found
```bash
# Train model first
python scripts/train_model.py

# Check models directory
ls -la models/
```

### High Memory Usage
Reduce `N_ESTIMATORS` or `MAX_DEPTH` in `.env` during training

### Slow Predictions
Check `INFERENCE_BATCH_SIZE` and consider adding caching (Redis)

## 📝 Logging

Logs are written to `logs/app.log` in JSON format:

```bash
# View logs
tail -f logs/app.log

# Pretty print JSON logs
tail -f logs/app.log | jq
```

## 🚢 Deployment

### Production Checklist
- [ ] Set `ENVIRONMENT=production` in `.env`
- [ ] Set `DEBUG=false`
- [ ] Configure real PostgreSQL instance
- [ ] Set strong database passwords
- [ ] Configure CORS for frontend domain
- [ ] Set up log aggregation
- [ ] Enable health checks
- [ ] Configure backups
- [ ] Set up monitoring/alerting

### Docker Production Build
```bash
docker build -f docker/Dockerfile -t anomaly-detection:1.0 .
docker run -d -p 8000:8000 --env-file .env anomaly-detection:1.0
```

### Kubernetes Deployment
```bash
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
```

## 📚 API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🤝 Contributing

1. Create feature branch: `git checkout -b feature/anomaly-detection`
2. Commit changes: `git commit -m "Add anomaly detection"`
3. Push to branch: `git push origin feature/anomaly-detection`
4. Open Pull Request

## 📄 License

MIT License - See LICENSE file for details

## 👨‍💻 Author

Built as a production-grade machine learning system demonstration.

---

**Key Achievements:**
- ✅ Production backend architecture
- ✅ Real-time ML inference pipeline
- ✅ Async/event-driven design
- ✅ Database persistence layer
- ✅ REST API with Swagger docs
- ✅ Containerized deployment
- ✅ Structured logging
- ✅ Comprehensive error handling
- ✅ Clean modular codebase
- ✅ Resume-worthy systems design

**For inquiries or improvements**, feel free to contribute!

"""
Getting Started Guide
"""

# Create getting started documentation
guide_content = """
# Getting Started Guide - Telemetry Anomaly Detection Pipeline

## Step 1: Prepare Your Environment

### Option A: Using Docker (Recommended)

```bash
# 1. Navigate to project
cd /Users/ravishankar/Desktop/anomaly/telemetry-anomaly-pipeline

# 2. Verify Docker is running
docker --version
docker-compose --version

# 3. Create .env file
cp .env.example .env

# 4. Bring up services
docker-compose up -d

# 5. Check health
curl http://localhost:8000/health
```

### Option B: Local Python Setup

```bash
# 1. Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start PostgreSQL locally
# Option: Docker
docker run -d --name postgres_anomaly \\
  -e POSTGRES_USER=anomaly \\
  -e POSTGRES_PASSWORD=anomaly \\
  -e POSTGRES_DB=telemetry_anomaly \\
  -p 5432:5432 \\
  postgres:15-alpine

# 4. Update .env
cp .env.example .env
# Verify DATABASE_URL is set to localhost

# 5. Run application
uvicorn src.app.main:app --reload
```

## Step 2: Prepare Dataset

The CICIDS2017 dataset is already extracted. Copy it to the data/raw directory:

```bash
python scripts/setup_data.py
```

Or manually:
```bash
cp /Users/ravishankar/Desktop/anomaly/MachineLearningCVE/*.csv data/raw/
```

Verify:
```bash
ls data/raw/
# You should see 8 CSV files
```

## Step 3: Train ML Model

Train the model on the dataset:

```bash
# Using Docker
docker-compose exec app python scripts/train_model.py

# Or locally
python scripts/train_model.py
```

This will:
- Load all CSV files
- Preprocess and normalize data
- Train RandomForest model
- Evaluate performance
- Save model artifacts

Expected output:
```
================================================================================
STARTING DATA PREPROCESSING PIPELINE
================================================================================
...
================================================================================
STARTING ML TRAINING PIPELINE
...
MODEL ACCURACY: 0.9854
PRECISION: 0.9812
RECALL: 0.9891
F1 SCORE: 0.9851
================================================================================
ML TRAINING PIPELINE COMPLETE
================================================================================
```

## Step 4: Test the API

### Health Check
```bash
curl http://localhost:8000/health
```

### Make a Prediction
```bash
curl -X POST http://localhost:8000/api/predict \\
  -H "Content-Type: application/json" \\
  -d '{
    "features": {
      "destination_port": 443,
      "flow_duration": 1024.5,
      "total_fwd_packets": 10,
      "total_bwd_packets": 8,
      "total_length_fwd": 512,
      "total_length_bwd": 256,
      "flow_bytes_per_sec": 512.0,
      "flow_packets_per_sec": 18.0
    }
  }'
```

### Get Model Metrics
```bash
curl http://localhost:8000/api/metrics
```

### View API Documentation
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Step 5: Monitor Performance

### Check Recent Anomalies
```bash
curl http://localhost:8000/api/recent-anomalies?limit=50
```

### Get Traffic Statistics
```bash
curl http://localhost:8000/api/traffic-stats?hours=24
```

### View Logs
```bash
# If using Docker
docker-compose logs app

# Or locally
tail -f logs/app.log
```

## Project Structure Explained

- **src/app/** - FastAPI backend with API routes
- **src/ml/** - Machine learning pipeline (preprocessing, training, inference)
- **src/pipeline/** - Orchestration and workflow management
- **src/streaming/** - Real-time event streaming
- **src/config/** - Configuration and logging setup
- **src/common/** - Shared utilities and exceptions
- **scripts/** - CLI tools for training and setup
- **docker/** - Containerization files
- **data/** - Dataset storage
- **models/** - Trained model artifacts

## Key Files

| File | Purpose |
|------|---------|
| `src/app/main.py` | FastAPI application entry point |
| `src/ml/preprocessing/loader.py` | Load CSV files |
| `src/ml/training/trainer.py` | Train ML models |
| `src/ml/inference/predictor.py` | Make predictions |
| `src/pipeline/training_pipeline.py` | End-to-end training orchestration |
| `scripts/train_model.py` | CLI script to train model |
| `scripts/setup_data.py` | CLI script to copy dataset |

## Common Commands

```bash
# Setup
python scripts/setup_data.py           # Copy dataset
python scripts/train_model.py          # Train model

# Development
uvicorn src.app.main:app --reload      # Run with auto-reload
pytest                                  # Run tests

# Docker
docker-compose up -d                   # Start all services
docker-compose logs -f app             # View logs
docker-compose down                    # Stop services
docker-compose down -v                 # Stop and remove volumes

# API Testing
curl http://localhost:8000/health      # Health check
curl http://localhost:8000/docs        # Swagger UI
```

## Troubleshooting

### Port Already in Use
```bash
# Find process using port 8000
lsof -i :8000

# Kill process
kill -9 <PID>
```

### Database Connection Failed
```bash
# Check if PostgreSQL is running
docker-compose logs postgres

# Restart PostgreSQL
docker-compose restart postgres
```

### Model Not Found
```bash
# Train model again
python scripts/train_model.py

# Verify model file exists
ls -lh models/model.pkl
```

### Import Errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Or in Docker
docker-compose rebuild app
```

## Next Steps

1. **Explore the API**: Use Swagger UI (http://localhost:8000/docs)
2. **Add custom models**: Modify `src/ml/training/trainer.py`
3. **Integrate with Kafka**: Update `src/streaming/simulator.py`
4. **Add authentication**: Use FastAPI security features
5. **Deploy to cloud**: Use Docker images with AWS/Azure/GCP
6. **Set up monitoring**: Integrate Prometheus/Grafana

## Performance Tuning

### For faster training:
- Reduce `N_ESTIMATORS` in `.env`
- Reduce dataset size with `max_rows` parameter
- Use multi-GPU training (modify `trainer.py`)

### For lower latency predictions:
- Increase `INFERENCE_BATCH_SIZE`
- Enable Redis caching (`ENABLE_CACHE=true`)
- Use model quantization

### For better accuracy:
- Increase `N_ESTIMATORS`
- Use ensemble methods
- Add feature engineering
- Fine-tune hyperparameters

## Support & Resources

- **Documentation**: See ARCHITECTURE.md
- **API Docs**: http://localhost:8000/docs
- **Code Comments**: Well-documented throughout
- **Logs**: Check logs/app.log for detailed information

---

**Happy anomaly detecting!** 🚀
"""

if __name__ == "__main__":
    print(guide_content)

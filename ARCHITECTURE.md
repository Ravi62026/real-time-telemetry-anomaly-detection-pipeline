# Real-Time Telemetry Anomaly Detection Pipeline - Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                   Real-Time Anomaly Detection Pipeline           │
└─────────────────────────────────────────────────────────────────┘

DATASET LAYER:
  CICIDS2017 CSV Files (8 files, ~1.7GB)
            ↓
            │ Data Ingestion & Merging
            ↓
  ┌─────────────────────────────────────────┐
  │  Preprocessing Pipeline                 │
  │  - Load multiple CSVs                   │
  │  - Handle NaN, Inf values               │
  │  - Feature normalization                │
  │  - Label encoding (BENIGN=0, ATTACK=1)  │
  └─────────────────────────────────────────┘
            ↓
  Processed Dataset
            ↓
  ┌─────────────────────────────────────────┐
  │  ML Training Pipeline                   │
  │  - Feature engineering                  │
  │  - Train/test split (80/20)             │
  │  - RandomForest + IsolationForest       │
  │  - Model evaluation & metrics           │
  │  - Save model artifacts (Joblib)        │
  └─────────────────────────────────────────┘
            ↓
  ┌─────────────────────────────────────────┐
  │  Models Directory                       │
  │  - model.pkl (trained RandomForest)     │
  │  - scaler.pkl (feature normalizer)      │
  │  - feature_names.pkl (column mapping)   │
  └─────────────────────────────────────────┘
            ↓
            │ (In Production)
            ↓
  ┌─────────────────────────────────────────┐
  │  Streaming Simulator                    │
  │  - Load CSV rows gradually              │
  │  - Emit as async events                 │
  │  - Configurable throughput              │
  └─────────────────────────────────────────┘
            ↓
  ┌─────────────────────────────────────────┐
  │  Async Queue / Event Bus                │
  │  - asyncio.Queue                        │
  │  - Event-driven architecture            │
  │  (Optional: Kafka integration)          │
  └─────────────────────────────────────────┘
            ↓
  ┌─────────────────────────────────────────┐
  │  Preprocessing Service                  │
  │  - Real-time feature normalization      │
  │  - Data validation                      │
  │  - Feature extraction                   │
  └─────────────────────────────────────────┘
            ↓
  ┌─────────────────────────────────────────┐
  │  Inference Service                      │
  │  - Load pre-trained model               │
  │  - Run predictions                      │
  │  - Compute confidence scores            │
  │  - Classify anomalies                   │
  └─────────────────────────────────────────┘
            ↓
  ┌─────────────────────────────────────────┐
  │  PostgreSQL Database Layer              │
  │  - Store predictions                    │
  │  - Store telemetry data                 │
  │  - Store metrics & statistics           │
  │  - Query historical data                │
  └─────────────────────────────────────────┘
            ↓
  ┌─────────────────────────────────────────┐
  │  FastAPI Backend                        │
  │  - /health                              │
  │  - /predict (single prediction)         │
  │  - /metrics (model performance)         │
  │  - /recent-anomalies (live feed)        │
  │  - /traffic-stats (aggregated stats)    │
  │  - /model-status (pipeline health)      │
  └─────────────────────────────────────────┘
            ↓
  ┌─────────────────────────────────────────┐
  │  Frontend/Monitoring                    │
  │  - Real-time WebSocket feed             │
  │  - REST API consumption                 │
  │  - Grafana/Prometheus integration       │
  └─────────────────────────────────────────┘
```

## Project Structure

```
telemetry-anomaly-pipeline/
├── src/                                    # Source code
│   ├── app/                               # FastAPI backend
│   │   ├── api/                           # API routes
│   │   │   ├── __init__.py
│   │   │   ├── health.py
│   │   │   ├── predictions.py
│   │   │   ├── metrics.py
│   │   │   └── websocket.py
│   │   ├── models/                        # SQLAlchemy ORM models
│   │   │   ├── __init__.py
│   │   │   ├── telemetry.py
│   │   │   ├── prediction.py
│   │   │   └── metrics.py
│   │   ├── schemas/                       # Pydantic schemas
│   │   │   ├── __init__.py
│   │   │   ├── telemetry.py
│   │   │   ├── prediction.py
│   │   │   └── response.py
│   │   ├── services/                      # Business logic
│   │   │   ├── __init__.py
│   │   │   ├── inference_service.py
│   │   │   ├── prediction_service.py
│   │   │   ├── metrics_service.py
│   │   │   └── cache_service.py
│   │   ├── database/                      # Database config
│   │   │   ├── __init__.py
│   │   │   ├── connection.py
│   │   │   ├── session.py
│   │   │   └── migrations.py
│   │   └── main.py                        # FastAPI app
│   ├── ml/                                # ML pipeline
│   │   ├── preprocessing/                 # Data preprocessing
│   │   │   ├── __init__.py
│   │   │   ├── loader.py
│   │   │   ├── cleaner.py
│   │   │   ├── normalizer.py
│   │   │   └── transformer.py
│   │   ├── training/                      # Model training
│   │   │   ├── __init__.py
│   │   │   ├── trainer.py
│   │   │   ├── evaluator.py
│   │   │   ├── feature_engineer.py
│   │   │   └── hyperparameters.py
│   │   └── inference/                     # Real-time inference
│   │       ├── __init__.py
│   │       ├── predictor.py
│   │       ├── model_manager.py
│   │       └── confidence_scorer.py
│   ├── pipeline/                          # End-to-end orchestration
│   │   ├── __init__.py
│   │   ├── data_pipeline.py
│   │   ├── training_pipeline.py
│   │   └── inference_pipeline.py
│   ├── streaming/                         # Real-time streaming
│   │   ├── __init__.py
│   │   ├── simulator.py
│   │   ├── event_bus.py
│   │   ├── consumer.py
│   │   └── producer.py
│   ├── config/                            # Configuration
│   │   ├── __init__.py
│   │   ├── settings.py
│   │   ├── database.py
│   │   └── logging_config.py
│   └── common/                            # Shared utilities
│       ├── __init__.py
│       ├── logger.py
│       ├── exceptions.py
│       ├── types.py
│       └── utils.py
├── docker/                                # Docker configuration
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── .dockerignore
├── scripts/                               # CLI scripts
│   ├── train_model.py
│   ├── run_streaming.py
│   ├── generate_test_data.py
│   └── db_init.py
├── data/                                  # Data directories
│   ├── raw/                               # Original CSV files
│   └── processed/                         # Processed datasets
├── models/                                # Trained models
│   ├── model.pkl
│   ├── scaler.pkl
│   └── feature_names.pkl
├── logs/                                  # Application logs
├── tests/                                 # Unit tests
├── .env.example                           # Environment template
├── requirements.txt                       # Dependencies
├── README.md                              # Project README
├── ARCHITECTURE.md                        # This file
└── docker-compose.yml                     # Root compose file
```

## Core Components

### 1. Data Preprocessing Pipeline
- **Purpose**: Transform raw CICIDS2017 data into ML-ready format
- **Input**: 8 CSV files from MachineLearningCVE directory
- **Process**:
  - Load and merge all CSVs
  - Handle missing/infinite values
  - Feature normalization (StandardScaler)
  - Label encoding: BENIGN=0, ATTACK=1
- **Output**: Processed parquet/pickle files, feature metadata

### 2. ML Training Pipeline
- **Algorithm**: RandomForest + IsolationForest ensemble
- **Approach**:
  - 80/20 train/test split
  - Feature engineering and selection
  - Hyperparameter tuning
  - Cross-validation
- **Artifacts**: model.pkl, scaler.pkl, feature_names.pkl
- **Metrics**: Precision, Recall, F1, Confusion Matrix, ROC-AUC

### 3. Streaming Simulator
- **Purpose**: Simulate real-time network traffic
- **Behavior**:
  - Reads preprocessed data gradually
  - Emits events via async queue
  - Configurable ingestion rate (rows/sec)
  - Mimics production streaming behavior
- **Integration**: asyncio.Queue (easily upgradable to Kafka)

### 4. Async Inference Service
- **Purpose**: Real-time anomaly detection on streaming data
- **Process**:
  - Consume events from queue
  - Apply feature preprocessing
  - Load model and predict
  - Store results in PostgreSQL
- **Features**:
  - Batch inference for efficiency
  - Confidence scoring
  - Async/await for non-blocking I/O

### 5. PostgreSQL Database
- **Tables**:
  - `telemetry_events`: Raw telemetry data
  - `predictions`: Inference results + confidence
  - `model_metrics`: Training metrics
  - `alerts`: Detected anomalies
- **Indexing**: Optimized for time-series queries
- **Retention**: Configurable TTL

### 6. FastAPI Backend
- **Framework**: FastAPI with async support
- **Routes**:
  - `GET /health`: Service health
  - `POST /predict`: Single prediction
  - `GET /metrics`: Model performance stats
  - `GET /recent-anomalies`: Latest detections
  - `GET /traffic-stats`: Aggregated statistics
  - `WS /ws/live-feed`: WebSocket real-time feed
- **Features**:
  - Request validation (Pydantic)
  - Error handling
  - Request tracing
  - Rate limiting

### 7. Logging & Monitoring
- **Strategy**: Structured logging (JSON)
- **Levels**: DEBUG, INFO, WARNING, ERROR, CRITICAL
- **Destinations**: File + Console
- **Tracing**: Request IDs for distributed tracing
- **Metrics**: Prometheus-compatible format

## Data Flow

```
1. OFFLINE PHASE (One-time)
   Dataset CSV Files → Load → Preprocess → Train ML → Save Model

2. ONLINE PHASE (Real-time)
   CSV Simulation → Emit Events → Preprocess → Predict → Store → API
```

## Technology Stack

| Layer | Technology |
|-------|-----------|
| **Backend Framework** | FastAPI, Uvicorn |
| **Database** | PostgreSQL, SQLAlchemy |
| **Async Runtime** | asyncio, aiofiles |
| **ML/Data** | scikit-learn, pandas, NumPy |
| **Serialization** | Joblib, Pickle |
| **Streaming** | asyncio.Queue (Kafka-ready) |
| **Config** | python-dotenv, Pydantic |
| **Logging** | Python logging, structlog |
| **API** | FastAPI, Pydantic |
| **Container** | Docker, Docker Compose |
| **Testing** | pytest, pytest-asyncio |

## Deployment

- **Local Development**: `docker-compose up`
- **Services**:
  - `app`: FastAPI backend (port 8000)
  - `postgres`: PostgreSQL (port 5432)
  - `streaming`: Async event simulator
  - `inference`: Real-time predictor
- **Health Checks**: Integrated in docker-compose
- **Logs**: Volume-mounted for persistence

## Resume Value

This architecture demonstrates:
- ✅ Production backend engineering
- ✅ Real-time streaming systems
- ✅ ML ops & model serving
- ✅ Async/event-driven architecture
- ✅ Database design & optimization
- ✅ API design & best practices
- ✅ Docker & containerization
- ✅ Clean code organization
- ✅ Error handling & logging
- ✅ Scalable infrastructure patterns

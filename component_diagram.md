# PhishGuardAI Component Diagram

## System Components

### 1. User Interface Layer
- **Streamlit Web Application**
  - Email Analysis Dashboard
  - URL Analysis Dashboard
  - Combined Analysis Interface
  - Real-time Results Display
  - Authentication Portal

### 2. API Gateway Layer
- **FastAPI Service Router**
  - Request Routing
  - Load Balancing
  - Authentication Middleware
  - Rate Limiting
  - Request Validation

### 3. Security Layer
- **Zero Trust Security Module**
  - Identity Verification
  - Access Control Manager
  - Threat Detection Engine
  - Encryption/Decryption Service
  - Security Event Logger

### 4. Business Logic Layer
- **Analysis Orchestrator**
  - Input Validation Service
  - Feature Extraction Service
  - ML Model Inference Service
  - Result Aggregation Service
  - Alert Generation Service

### 5. Machine Learning Layer
- **ML Model Services**
  - Email Classifier (NLP Pipeline)
  - URL Classifier (Pattern Analysis)
  - Ensemble Model Manager
  - Model Retraining Service
  - Feature Store

### 6. Data Layer
- **Data Management Services**
  - Input Queue (Redis/Kafka)
  - Feature Cache (Redis)
  - Model Storage (Joblib/MLflow)
  - Results Database (PostgreSQL)
  - Logs Database (TimescaleDB)

### 7. Infrastructure Layer
- **Container Orchestration**
  - Kubernetes/Docker Swarm
  - Service Discovery (Consul)
  - Configuration Management (Vault)
  - Monitoring (Prometheus/Grafana)
  - Backup & Recovery

## Component Interactions

### User Interface → API Gateway
- HTTPS requests with JWT authentication
- Request validation and sanitization
- Rate limiting enforcement

### API Gateway → Security Layer
- Authentication token validation
- Authorization checks
- Threat scanning of inputs

### Security Layer → Business Logic
- Decrypted/validated requests
- User context propagation
- Security event logging

### Business Logic → ML Layer
- Preprocessed feature vectors
- Model inference requests
- Confidence thresholds

### ML Layer → Data Layer
- Feature persistence
- Model updates
- Result caching

### Data Layer → Infrastructure
- Persistent storage operations
- Backup scheduling
- Resource scaling triggers

## Microservice Architecture

Each component runs as an independent microservice with:
- Containerized deployment
- Independent scaling
- Circuit breaker patterns
- Health check endpoints
- Distributed tracing
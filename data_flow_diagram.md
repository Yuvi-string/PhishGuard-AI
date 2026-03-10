# PhishGuardAI Data Flow Diagram

## Real-time Processing Pipeline

### Stage 1: Input Reception
```
User Input (Email/URL) → API Gateway → Input Validation
     ↓
Input Sanitization → Threat Screening → Queue for Processing
```

### Stage 2: Feature Extraction
```
Raw Input → Text Preprocessing → Feature Engineering → Vectorization
     ↓
URL Parsing → Domain Analysis → Pattern Recognition → Feature Vector
```

### Stage 3: ML Inference
```
Feature Vector → Model Selection → Ensemble Prediction → Confidence Scoring
     ↓
Result Aggregation → Threshold Comparison → Classification Decision
```

### Stage 4: Decision & Response
```
Classification Result → Alert Generation → Response Formatting → User Interface
     ↓
Security Logging → Audit Trail → Result Caching → Feedback Loop
```

## Detailed Data Flow

### 1. Email Analysis Flow
```
Email Input → Subject/Body Extraction → NLP Preprocessing → TF-IDF Vectorization
     ↓
Text Features → Linguistic Patterns → Suspicion Indicators → Email Classifier
     ↓
Phishing Score → Confidence Level → Final Classification → Result Response
```

### 2. URL Analysis Flow
```
URL Input → URL Parsing → Domain Analysis → Suspicious Pattern Detection
     ↓
URL Features → SSL/TLS Check → Domain Reputation → URL Classifier
     ↓
Threat Score → Risk Assessment → Final Classification → Result Response
```

### 3. Combined Analysis Flow
```
Email + URL Input → Parallel Processing → Feature Fusion → Ensemble Model
     ↓
Combined Score → Risk Assessment → Multi-Modal Classification → Result Response
```

## Asynchronous Processing Pipeline

### Message Queues
- Input Queue: Receives raw data for processing
- Feature Queue: Transfers extracted features to ML services
- Result Queue: Distributes results to response handlers

### Processing Workers
- Text Processing Worker: Handles NLP and feature extraction
- ML Inference Worker: Performs model predictions
- Response Worker: Formats and delivers results

## Security Data Flow

### Zero Trust Verification
```
User Request → Identity Verification → Permission Check → Data Encryption
     ↓
Input Validation → Threat Scanning → Secure Processing → Encrypted Response
```

### Audit Trail
```
Input Received → Processed By → Model Used → Result Generated → Stored Log
     ↓
User Action → System Response → Security Event → Compliance Record
```

## Scalability Flow

### Load Distribution
```
API Gateway → Load Balancer → Multiple Processing Nodes
     ↓
Auto-scaling Based on Queue Depth → Resource Allocation → Performance Monitoring
```

### Caching Strategy
```
Frequent Requests → Cache Check → Cached Result (if available)
     ↓
Cache Miss → Full Processing → Result Caching → Response Delivery
```
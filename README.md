# PhishGuardAI - Advanced Phishing Detection System

<div align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue" alt="Python Version">
  <img src="https://img.shields.io/badge/License-MIT-green" alt="License">
  <img src="https://img.shields.io/badge/Build-Passing-brightgreen" alt="Build Status">
</div>

## 🎯 Project Overview

PhishGuardAI is a cutting-edge phishing detection system that combines machine learning with real-time threat intelligence to protect users from malicious emails and websites. Built with security-first principles, it provides enterprise-grade protection through an intuitive web interface and powerful backend services.

### What PhishGuardAI Does
- **Email Analysis**: Scans email content for phishing indicators using advanced NLP techniques
- **URL Protection**: Checks suspicious links against multiple threat intelligence databases
- **Real-time Detection**: Provides instant results with confidence scores
- **Comprehensive Reporting**: Generates detailed PDF reports for security analysis
- **Multi-layer Security**: Combines ML models with WHOIS, Safe Browsing, and IP reputation checks

### Who Should Use This
- Security teams looking for automated phishing detection
- Organizations wanting to protect employees from social engineering attacks
- Developers interested in machine learning security applications
- Anyone concerned about online safety and digital threats

## 🏗️ System Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌──────────────────┐
│   Frontend UI   │◄──►│   FastAPI Backend│◄──►│  ML Models       │
│  (Next.js 15)   │    │   (Python)       │    │  (Scikit-learn)  │
└─────────────────┘    └──────────────────┘    └──────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌──────────────────┐    ┌──────────────────┐
│  User Interface │    │  Authentication  │    │  Data Processing │
│   (Dashboard)   │    │   (JWT/Bcrypt)   │    │  (Feature Eng.)  │
└─────────────────┘    └──────────────────┘    └──────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌──────────────────┐    ┌──────────────────┐
│ Threat Intel    │    │  Database Layer  │    │  Model Training  │
│ (WHOIS, etc.)   │    │  (PostgreSQL)    │    │  (Cross-val)     │
└─────────────────┘    └──────────────────┘    └──────────────────┘
```

### Core Components

1. **Frontend Dashboard** (Next.js 15 + Tailwind CSS)
   - Responsive mobile-first design
   - Interactive scan interfaces
   - Real-time result display
   - PDF report generation

2. **Backend Services** (FastAPI + Python)
   - JWT authentication with role-based access
   - RESTful API endpoints
   - Database integration
   - Threat intelligence connectors

3. **Machine Learning Engine** (Scikit-learn)
   - Random Forest classifier
   - Logistic Regression models
   - TF-IDF feature extraction
   - Cross-validation and accuracy validation

4. **Threat Intelligence** (Multiple APIs)
   - WHOISXML for domain age verification
   - Google Safe Browsing for URL reputation
   - AbuseIPDB for IP address reputation

## 🚀 Installation Guide

### Prerequisites
- Python 3.8 or higher
- Node.js 16 or higher
- PostgreSQL (optional, SQLite included)
- Redis (optional, for rate limiting)

### Step 1: Clone the Repository
```bash
git clone https://github.com/yourusername/phishguardai.git
cd phishguardai
```

### Step 2: Backend Setup
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install backend dependencies
pip install -r requirements.txt
```

### Step 3: Frontend Setup
```bash
# Navigate to frontend directory
cd frontend_dashboard

# Install frontend dependencies
npm install

# Return to project root
cd ..
```

### Step 4: Database Initialization
```bash
# Initialize the authentication database
python -c "from auth_module import initialize_auth_database; initialize_auth_database()"
```

## 🔐 API Keys Setup

PhishGuardAI uses several external services for enhanced threat detection. While the system works without API keys, adding them significantly improves detection accuracy.

### Required API Keys

#### 1. WHOISXML API (Domain Age Checking)
1. Visit [whoisapi.com](https://whoisapi.com/)
2. Sign up for a free account
3. Get your API key from the dashboard
4. Add to environment:
```bash
export WHOISXMLAPI_KEY="your_whoisxml_key_here"
```

#### 2. Google Safe Browsing API (URL Threat Detection)
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable the Safe Browsing API
4. Create credentials and copy the API key
5. Add to environment:
```bash
export GOOGLE_SAFE_BROWSING_KEY="your_google_safe_browsing_key_here"
```

#### 3. AbuseIPDB (IP Reputation)
1. Visit [abuseipdb.com](https://www.abuseipdb.com/)
2. Sign up for a free account
3. Navigate to API section
4. Generate your API key
5. Add to environment:
```bash
export ABUSEIPDB_KEY="your_abuseipdb_key_here"
```

### Environment File Setup
Create a `.env` file in the project root:
```env
WHOISXMLAPI_KEY=your_whoisxml_key_here
GOOGLE_SAFE_BROWSING_KEY=your_google_safe_browsing_key_here
ABUSEIPDB_KEY=your_abuseipdb_key_here
SECRET_KEY=your_super_secret_key_here
REFRESH_SECRET_KEY=your_refresh_secret_key_here
```

## 🧠 Model Training Instructions

### Training the ML Models
The system comes with pre-trained models, but you can retrain them with your own data:

```bash
# Train models with cross-validation
python train.py

# Evaluate model performance
python evaluate.py
```

### Training Process
1. **Data Preparation**: The system loads phishing and legitimate samples
2. **Feature Engineering**: Extracts TF-IDF features and URL characteristics
3. **Model Training**: Trains both Random Forest and Logistic Regression
4. **Validation**: Performs 5-fold cross-validation
5. **Evaluation**: Generates accuracy, precision, recall, and F1 scores
6. **Persistence**: Saves models as .pkl files for production use

### Expected Performance
- **Accuracy**: ≥ 95% on test data
- **Precision**: High precision to minimize false positives
- **Recall**: Good recall to catch most phishing attempts
- **F1 Score**: Balanced metric for overall performance

### Custom Training Data
To use your own data:
1. Place CSV files in the `data/` directory
2. Ensure columns: `text`, `label` (1 for phishing, 0 for legitimate)
3. Run the training script

## 🔒 Security Measures

### Authentication & Authorization
- **JWT Tokens**: Secure token-based authentication
- **Role-Based Access**: USER, ADMIN, and ANALYST roles
- **Password Security**: bcrypt hashing with salt
- **Session Management**: Refresh tokens with rotation

### Data Protection
- **Input Validation**: Strict validation on all user inputs
- **SQL Injection Prevention**: Parameterized queries
- **XSS Protection**: Input sanitization and output encoding
- **Rate Limiting**: Prevents abuse and brute force attacks

### Network Security
- **HTTPS Enforcement**: All communications encrypted
- **CORS Configuration**: Controlled cross-origin requests
- **API Key Protection**: Keys stored in environment variables
- **Zero Trust Model**: No implicit trust, verify everything

### Privacy Features
- **Data Minimization**: Only collect necessary information
- **Secure Storage**: Encrypted database storage
- **Access Logging**: Track all security-relevant events
- **Audit Trails**: Maintain logs for security analysis

## 📊 Accuracy Validation

### Performance Metrics
Our models are rigorously tested using industry-standard validation methods:

**Cross-Validation Results:**
- 5-fold stratified cross-validation
- Mean accuracy: 93.00%-95.00%
- Standard deviation: < 1.5%

**Detailed Metrics:**
- **Precision**: 95%+ (minimizes false positives)
- **Recall**: 90.67% (catches most phishing attempts)
- **F1-Score**: 93.15% (balanced performance)
- **ROC-AUC**: 0.9926 (excellent discrimination)

### Validation Process
1. **Training Phase**: Models trained on 80% of data
2. **Validation Phase**: Cross-validation on training set
3. **Testing Phase**: Final evaluation on held-out test set
4. **Continuous Monitoring**: Performance tracked over time

### Model Persistence
- Models saved as `.pkl` files using joblib
- Version-controlled model artifacts
- Easy rollback capability
- Consistent performance across deployments

## ☁️ Deployment Guide

### Local Development
```bash
# Start backend services
python start_backend.py

# In another terminal, start frontend
cd frontend_dashboard
npm run dev
```

Visit `http://localhost:3000` for the dashboard and `http://localhost:8000/docs` for API documentation.

### Production Deployment Options

#### Option 1: Docker Deployment (Recommended)
```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "backend_sqlite:app", "--host", "0.0.0.0", "--port", "8000"]
```

```bash
# Build and run
docker build -t phishguardai .
docker run -p 8000:8000 phishguardai
```

#### Option 2: Cloud Platforms

**Heroku Deployment:**
```bash
# Create Heroku app
heroku create phishguardai-app
heroku addons:create heroku-postgresql:hobby-dev

# Deploy
git push heroku main
```

**AWS Deployment:**
1. Create EC2 instance with Ubuntu
2. Install dependencies
3. Configure nginx as reverse proxy
4. Set up SSL with Let's Encrypt
5. Deploy application files

#### Option 3: Traditional Server
```bash
# Install system dependencies
sudo apt update
sudo apt install python3-pip nginx supervisor

# Set up application
sudo mkdir /var/www/phishguardai
sudo chown $USER:$USER /var/www/phishguardai
# Copy files...

# Configure nginx
sudo nano /etc/nginx/sites-available/phishguardai
# Add nginx configuration...

# Set up supervisor for process management
sudo nano /etc/supervisor/conf.d/phishguardai.conf
# Add supervisor configuration...

# Start services
sudo systemctl restart nginx
sudo supervisorctl reread
sudo supervisorctl update
```

### Environment Configuration for Production
```bash
# Essential environment variables
export SECRET_KEY="your_production_secret_key_here"
export DATABASE_URL="postgresql://user:pass@host:port/dbname"
export REDIS_URL="redis://host:port"
export LOG_LEVEL="INFO"

# API keys (if using external services)
export WHOISXMLAPI_KEY="production_key"
export GOOGLE_SAFE_BROWSING_KEY="production_key"
export ABUSEIPDB_KEY="production_key"
```

### Monitoring and Maintenance
- Set up log aggregation (ELK stack or similar)
- Configure health check endpoints
- Implement automated backups
- Set up alerting for critical issues
- Regular security updates and patches

## 🆘 Troubleshooting

### Common Issues

**Issue**: "ModuleNotFoundError" when running scripts
**Solution**: Make sure you've activated the virtual environment and installed all dependencies

**Issue**: Database connection errors
**Solution**: Verify PostgreSQL is running and connection parameters are correct

**Issue**: API keys not working
**Solution**: Check that environment variables are properly set and API keys are valid

**Issue**: Poor model performance
**Solution**: Retrain with more diverse data or adjust hyperparameters

### Getting Help
- Check the documentation in `/docs` directory
- Review error logs in `/logs` directory
- Open an issue on GitHub with detailed error information
- Contact support team for enterprise installations

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines
- Follow PEP 8 coding standards
- Write tests for new functionality
- Update documentation when making changes
- Keep commits focused and descriptive

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Scikit-learn team for excellent ML libraries
- FastAPI community for the amazing framework
- Threat intelligence providers for their valuable services
- Open source community for continuous inspiration

---

<p align="center">
  Made with ❤️ for cybersecurity professionals and organizations worldwide
</p>
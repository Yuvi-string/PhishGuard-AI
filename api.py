from fastapi import FastAPI, HTTPException, Depends, status, Request, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, Any

import re
import logging
import hashlib
import secrets
from datetime import datetime, timedelta
from ml_models import PhishingDetectionModel
from data_preprocessing import DataPreprocessor
import os
import jwt
from passlib.context import CryptContext
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import redis
import asyncio
from contextlib import asynccontextmanager
import time
import json
from enum import Enum
from uuid import uuid4

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Simple password hashing using hashlib (avoiding bcrypt 72-byte limit issues)
import hashlib
import secrets

def get_password_hash(password: str) -> str:
    """Hash password using SHA-256 with salt"""
    salt = secrets.token_hex(16)
    pwdhash = hashlib.sha256((password + salt).encode()).hexdigest()
    return f"{salt}${pwdhash}"

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash"""
    try:
        salt, stored_hash = hashed_password.split('$')
        pwdhash = hashlib.sha256((plain_password + salt).encode()).hexdigest()
        return pwdhash == stored_hash
    except:
        return False



# JWT configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Redis client for caching and rate limiting
redis_client = None
try:
    redis_client = redis.Redis(host=os.getenv("REDIS_HOST", "localhost"), 
                              port=int(os.getenv("REDIS_PORT", 6379)), 
                              db=0, decode_responses=True)
    redis_client.ping()  # Test connection
except Exception as e:
    logger.warning(f"Redis not available: {e}. Caching and rate limiting will be disabled.")

# Security schemes
security = HTTPBearer()

# Initialize FastAPI app
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting PhishGuardAI API...")
    
    # Create default users for testing
    create_default_users()

    
    yield
    # Shutdown
    logger.info("Shutting down PhishGuardAI API...")

def create_default_users():
    """Create default admin and user accounts for testing"""
    global fake_users_db
    
    # Create admin user if not exists
    if "admin" not in fake_users_db:
        admin_user = UserInDB(
            username="admin",
            email="admin@phishguard.com",
            role=UserRole.ADMIN,
            is_active=True,
            hashed_password=get_password_hash("admin123!")
        )
        fake_users_db["admin"] = admin_user
        logger.info("Created default admin user (admin/admin123!)")
    
    # Create regular user if not exists
    if "user" not in fake_users_db:
        regular_user = UserInDB(
            username="user",
            email="user@phishguard.com",
            role=UserRole.USER,
            is_active=True,
            hashed_password=get_password_hash("user123!")
        )
        fake_users_db["user"] = regular_user
        logger.info("Created default user (user/user123!)")





app = FastAPI(
    title="PhishGuardAI API",
    description="Machine Learning Based Phishing Email & URL Detection System",
    version="1.0.0",
    lifespan=lifespan
)

# Security headers middleware
class SecurityHeadersMiddleware:
    async def __call__(self, scope, receive, send):
        async def send_wrapper(message):
            if message['type'] == 'http.response.start':
                message.setdefault('headers', []).extend([
                    (b'X-Content-Type-Options', b'nosniff'),
                    (b'X-Frame-Options', b'DENY'),
                    (b'X-XSS-Protection', b'1; mode=block'),
                    (b'Strict-Transport-Security', b'max-age=31536000; includeSubDomains'),
                    (b'Referrer-Policy', b'strict-origin-when-cross-origin'),
                    (b'Content-Security-Policy', b"default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval'; style-src 'self' 'unsafe-inline';")
                ])
            await send(message)
        await self.app(scope, receive, send_wrapper)
    
    def __init__(self, app):
        self.app = app

app.add_middleware(SecurityHeadersMiddleware)

# Add CORS middleware - Allow all common frontend development ports
CORS_ORIGINS = [
    "http://localhost",
    "http://localhost:3000",
    "http://localhost:5173",
    "http://localhost:5174",
    "http://localhost:5175",
    "http://localhost:5176",
    "http://localhost:5177",
    "http://localhost:5178",
    "http://localhost:5179",
    "http://localhost:5180",
    "http://127.0.0.1",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:5174",
    "http://127.0.0.1:5175",
    "http://127.0.0.1:5176",
    "http://127.0.0.1:5177",
    "http://127.0.0.1:5178",
    "http://127.0.0.1:5179",
    "http://127.0.0.1:5180",
]

# Allow custom origins from environment variable
env_origins = os.getenv("ALLOWED_ORIGINS", "")
if env_origins:
    CORS_ORIGINS.extend([origin.strip() for origin in env_origins.split(",") if origin.strip()])

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    max_age=3600,
)


# Load the trained model - use enhanced model by default
model_path = os.getenv('MODEL_PATH', 'models/best_phishing_model.pkl')
detector = PhishingDetectionModel()

# Attempt to load the model
try:
    detector.load_model(model_path)
    logger.info(f"Enhanced model loaded successfully from {model_path}")
except FileNotFoundError:
    # Fallback to old model path for backward compatibility
    fallback_path = 'phishing_detection_model.pkl'
    try:
        detector.load_model(fallback_path)
        logger.info(f"Model loaded from fallback path: {fallback_path}")
    except FileNotFoundError:
        logger.warning(f"Model file not found at {model_path} or {fallback_path}. Model needs to be trained first.")
    except Exception as e:
        logger.error(f"Error loading model from fallback: {str(e)}")
except Exception as e:
    logger.error(f"Error loading model: {str(e)}")


# Pydantic models for request/response
class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"
    ANALYST = "analyst"

class User(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(..., pattern=r'^[\w\.-]+@[\w\.-]+\.\w+$')
    role: UserRole = UserRole.USER
    is_active: bool = True


class UserInDB(User):
    hashed_password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[UserRole] = None

class EmailAnalysisRequest(BaseModel):
    subject: str = Field(..., min_length=1, max_length=500, description="Email subject line")
    body: str = Field(..., min_length=1, max_length=5000, description="Email body content")

class UrlAnalysisRequest(BaseModel):
    url: str = Field(..., min_length=1, max_length=2000, description="URL to analyze")

class CombinedAnalysisRequest(BaseModel):
    subject: Optional[str] = Field(None, max_length=500, description="Email subject line")
    body: Optional[str] = Field(None, max_length=5000, description="Email body content")
    url: Optional[str] = Field(None, max_length=2000, description="URL to analyze")

class PredictionResponse(BaseModel):
    prediction: int = Field(..., description="Prediction result (1 for phishing, 0 for legitimate)")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score")
    probability: float = Field(..., ge=0.0, le=1.0, description="Probability of phishing")
    message: str = Field(..., description="Human-readable result message")
    timestamp: str = Field(..., description="Timestamp of the analysis")
    analysis_id: str = Field(..., description="Unique identifier for this analysis")

class HealthCheckResponse(BaseModel):
    status: str = Field(..., description="Health status")
    timestamp: str = Field(..., description="Current timestamp")
    model_loaded: bool = Field(..., description="Whether the ML model is loaded")
    version: str = Field(..., description="API version")

class AnalysisHistoryItem(BaseModel):
    analysis_id: str
    user_id: str
    input_type: str
    timestamp: str
    prediction: int
    confidence: float

# In-memory user database (in production, use a real database)
fake_users_db: Dict[str, UserInDB] = {}




def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def authenticate_user(username: str, password: str):
    if username not in fake_users_db:
        return False
    user = fake_users_db[username]
    if not verify_password(password, user.hashed_password):
        return False
    return user

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        role: str = payload.get("role")
        if username is None or role is None:
            raise credentials_exception
        token_data = TokenData(username=username, role=UserRole(role))
    except jwt.JWTError:
        raise credentials_exception
    
    user = fake_users_db.get(username)
    if user is None:
        raise credentials_exception
    return user

async def get_current_active_user(current_user: UserInDB = Depends(get_current_user)):
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

def check_rate_limit(identifier: str, limit: int = 10, window: int = 60) -> bool:
    """Check if the identifier has exceeded the rate limit"""
    if not redis_client:
        return True  # If Redis is not available, skip rate limiting
    
    key = f"rate_limit:{identifier}"
    current = redis_client.get(key)
    
    if current is None:
        redis_client.setex(key, window, 1)
        return True
    
    current_requests = int(current)
    if current_requests >= limit:
        return False
    
    redis_client.incr(key)
    return True

def validate_url(url: str) -> bool:
    """Validate URL format and prevent SSRF attacks"""
    if not url:
        return False
    
    from urllib.parse import urlparse
    import socket
    import ipaddress
    
    try:
        parsed = urlparse(url)
        
        # Check if scheme is allowed
        if parsed.scheme not in ['http', 'https']:
            return False
        
        # Resolve hostname to IP to check for private addresses
        hostname = parsed.hostname
        if not hostname:
            return False
        
        # Block private/local IP addresses to prevent SSRF
        try:
            ip = socket.gethostbyname(hostname)
            ip_obj = ipaddress.ip_address(ip)
            
            # Block private IP ranges
            if ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_link_local:
                if hostname.lower() not in ['localhost']:
                    return False
        except socket.gaierror:
            # If DNS resolution fails, still validate the domain format
            pass
        
        # Block internal domains
        internal_domains = ['.internal', '.local', '.svc.cluster.local']
        if any(domain in hostname.lower() for domain in internal_domains):
            return False
        
        # Basic URL pattern validation
        url_pattern = re.compile(
            r'^https?://'  # http:// or https://
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
            r'localhost|'  # localhost...
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
            r'(?::\d+)?'  # optional port
            r'(?:/?|[/?]\S+)$', re.IGNORECASE)
        
        return url_pattern.match(url) is not None
        
    except Exception:
        return False

def sanitize_input(text: str) -> str:
    """Comprehensive input sanitization to prevent XSS and other injection attacks"""
    if not isinstance(text, str):
        return ""
    
    import html
    import re
    
    # HTML encode special characters
    sanitized = html.escape(text)
    
    # Remove or encode potentially dangerous patterns
    dangerous_patterns = [
        r'<script[^>]*>.*?</script>',  # Script tags
        r'javascript:\s*',             # JavaScript protocol
        r'on\w+\s*=\s*["\'][^"\']*?["\']',  # Event handlers
        r'data:text/html',              # Data URI
        r'vbscript:',                   # VBScript
        r'expression\s*\(',           # CSS expression
        r'<iframe[^>]*>.*?</iframe>',  # Iframe tags
        r'<object[^>]*>.*?</object>',  # Object tags
        r'<embed[^>]*>.*?</embed>',    # Embed tags
    ]
    
    for pattern in dangerous_patterns:
        sanitized = re.sub(pattern, '', sanitized, flags=re.IGNORECASE | re.DOTALL)
    
    # Additional encoding for remaining potentially dangerous characters
    sanitized = sanitized.replace('javascript:', 'javascript&#58;') \
                      .replace('vbscript:', 'vbscript&#58;') \
                      .replace('data:', 'data&#58;')
    
    return sanitized

def log_analysis(user_id: str, input_type: str, prediction: int, confidence: float):
    """Log analysis for audit purposes"""
    analysis_item = AnalysisHistoryItem(
        analysis_id=str(uuid4()),
        user_id=user_id,
        input_type=input_type,
        timestamp=datetime.utcnow().isoformat(),
        prediction=prediction,
        confidence=confidence
    )
    
    # In production, store in a proper database
    logger.info(f"Analysis logged: {analysis_item.json()}")
    
    # Also cache in Redis if available
    if redis_client:
        redis_client.lpush(f"analysis_history:{user_id}", analysis_item.json())
        redis_client.ltrim(f"analysis_history:{user_id}", 0, 99)  # Keep last 100 entries

@app.middleware("http")
async def security_middleware(request: Request, call_next):
    start_time = time.time()
    
    # Add security headers to response
    response = await call_next(request)
    process_time = time.time() - start_time
    
    # Add security headers
    response.headers["X-Process-Time"] = str(process_time)
    response.headers["X-Robots-Tag"] = "none"
    response.headers["X-Permitted-Cross-Domain-Policies"] = "none"
    response.headers["X-Download-Options"] = "noopen"
    
    return response

@app.get("/", response_model=HealthCheckResponse)
async def root():
    """Root endpoint for health check"""
    return HealthCheckResponse(
        status="healthy",
        timestamp=datetime.utcnow().isoformat(),
        model_loaded=detector.best_model is not None,
        version="1.0.0"
    )

@app.get("/health", response_model=HealthCheckResponse)
async def health_check():
    """Health check endpoint"""
    return HealthCheckResponse(
        status="healthy",
        timestamp=datetime.utcnow().isoformat(),
        model_loaded=detector.best_model is not None,
        version="1.0.0"
    )

@app.post("/token", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    """OAuth2 compatible token login, get an access token for future requests"""
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username, "role": user.role.value}, 
        expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@app.post("/users/", response_model=User)
async def create_user(user: User, password: str, current_user: UserInDB = Depends(get_current_active_user)):
    """Create a new user - Admin only"""
    # Only admins can create users
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Only administrators can create users")
    
    if user.username in fake_users_db:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    hashed_password = get_password_hash(password)
    db_user = UserInDB(**user.dict(), hashed_password=hashed_password)
    fake_users_db[user.username] = db_user
    return user

@app.get("/users/", response_model=list)
async def get_all_users(current_user: UserInDB = Depends(get_current_active_user)):
    """Get all users - Admin only"""
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    return [
        {
            "username": user.username,
            "email": user.email,
            "role": user.role.value,
            "is_active": user.is_active
        }
        for user in fake_users_db.values()
    ]

@app.get("/users/me", response_model=dict)
async def get_current_user_info(current_user: UserInDB = Depends(get_current_active_user)):
    """Get current user information"""
    return {
        "username": current_user.username,
        "email": current_user.email,
        "role": current_user.role.value,
        "is_active": current_user.is_active
    }


@app.post("/predict/email", response_model=PredictionResponse)
async def predict_email(
    request: EmailAnalysisRequest,
    current_user: UserInDB = Depends(get_current_active_user)
):
    """Analyze email for phishing content"""
    try:
        # Rate limiting
        client_ip = request.client.host if hasattr(request, 'client') else "unknown"
        if not check_rate_limit(f"email:{current_user.username}:{client_ip}", limit=50, window=300):
            raise HTTPException(status_code=429, detail="Rate limit exceeded")
        
        # Sanitize inputs
        subject = sanitize_input(request.subject)
        body = sanitize_input(request.body)
        
        # Validate inputs
        if len(subject.strip()) == 0:
            raise HTTPException(status_code=400, detail="Subject cannot be empty")
        
        # Check if model is loaded
        if detector.best_model is None:
            raise HTTPException(status_code=500, detail="Model not loaded. Contact administrator.")
        
        # Make prediction
        result = detector.predict(subject=subject, body=body, url=None)
        
        # Log the analysis
        log_analysis(current_user.username, "email", result['prediction'], result['confidence'])
        
        # Prepare response
        message = "Phishing detected" if result['prediction'] == 1 else "Legitimate email"
        analysis_id = str(uuid4())
        
        response = PredictionResponse(
            prediction=result['prediction'],
            confidence=result['confidence'],
            probability=result['probability'],
            message=message,
            timestamp=datetime.utcnow().isoformat(),
            analysis_id=analysis_id
        )
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in email prediction: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error during analysis")

@app.post("/predict/url", response_model=PredictionResponse)
async def predict_url(
    request: UrlAnalysisRequest,
    current_user: UserInDB = Depends(get_current_active_user)
):
    """Analyze URL for phishing indicators"""
    try:
        # Rate limiting
        client_ip = request.client.host if hasattr(request, 'client') else "unknown"
        if not check_rate_limit(f"url:{current_user.username}:{client_ip}", limit=50, window=300):
            raise HTTPException(status_code=429, detail="Rate limit exceeded")
        
        url = request.url.strip()
        
        # Validate URL
        if not validate_url(url):
            raise HTTPException(status_code=400, detail="Invalid URL format")
        
        # Check if model is loaded
        if detector.best_model is None:
            raise HTTPException(status_code=500, detail="Model not loaded. Contact administrator.")
        
        # Make prediction
        result = detector.predict(subject=None, body=None, url=url)
        
        # Log the analysis
        log_analysis(current_user.username, "url", result['prediction'], result['confidence'])
        
        # Prepare response
        message = "Phishing URL detected" if result['prediction'] == 1 else "Safe URL"
        analysis_id = str(uuid4())
        
        return PredictionResponse(
            prediction=result['prediction'],
            confidence=result['confidence'],
            probability=result['probability'],
            message=message,
            timestamp=datetime.utcnow().isoformat(),
            analysis_id=analysis_id
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in URL prediction: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error during analysis")

@app.post("/predict/combined", response_model=PredictionResponse)
async def predict_combined(
    request: CombinedAnalysisRequest,
    current_user: UserInDB = Depends(get_current_active_user)
):
    """Analyze combined email and URL for phishing indicators"""
    try:
        # Rate limiting
        client_ip = request.client.host if hasattr(request, 'client') else "unknown"
        if not check_rate_limit(f"combined:{current_user.username}:{client_ip}", limit=50, window=300):
            raise HTTPException(status_code=429, detail="Rate limit exceeded")
        
        # Sanitize inputs
        subject = sanitize_input(request.subject) if request.subject else ""
        body = sanitize_input(request.body) if request.body else ""
        url = request.url.strip() if request.url else ""
        
        # Validate inputs
        if not subject and not body and not url:
            raise HTTPException(status_code=400, detail="At least one field (subject, body, or url) must be provided")
        
        if url and not validate_url(url):
            raise HTTPException(status_code=400, detail="Invalid URL format")
        
        # Check if model is loaded
        if detector.best_model is None:
            raise HTTPException(status_code=500, detail="Model not loaded. Contact administrator.")
        
        # Make prediction
        result = detector.predict(
            subject=subject if subject else None,
            body=body if body else None,
            url=url if url else None
        )
        
        # Log the analysis
        log_analysis(current_user.username, "combined", result['prediction'], result['confidence'])
        
        # Prepare response
        message = "Phishing detected" if result['prediction'] == 1 else "Legitimate content"
        analysis_id = str(uuid4())
        
        return PredictionResponse(
            prediction=result['prediction'],
            confidence=result['confidence'],
            probability=result['probability'],
            message=message,
            timestamp=datetime.utcnow().isoformat(),
            analysis_id=analysis_id
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in combined prediction: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error during analysis")

@app.get("/model/info")
async def model_info(current_user: UserInDB = Depends(get_current_active_user)):
    """Get information about the loaded model"""
    if detector.best_model is None:
        return {"error": "No model loaded"}
    
    # Get model type
    model_type = type(detector.best_model).__name__
    
    # Get model performance if available
    best_model_name = None
    best_performance = {}
    
    if detector.models:
        # Find the model that was selected as best
        for name, model_info in detector.models.items():
            if model_info['model'] == detector.best_model:
                best_model_name = name
                best_performance = {
                    'accuracy': model_info['accuracy'],
                    'precision': model_info['precision'],
                    'recall': model_info['recall'],
                    'f1_score': model_info['f1_score'],
                    'auc': model_info['auc']
                }
                break
    
    return {
        "model_type": model_type,
        "best_model_name": best_model_name,
        "performance_metrics": best_performance,
        "model_loaded": True,
        "user_role": current_user.role.value
    }

@app.get("/analysis/history/{user_id}")
async def get_analysis_history(
    user_id: str,
    current_user: UserInDB = Depends(get_current_active_user)
):
    """Get analysis history for a user"""
    # Only admins can view other users' history
    if current_user.role != UserRole.ADMIN and current_user.username != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to view this history")
    
    # In production, fetch from a proper database
    if redis_client:
        history_json = redis_client.lrange(f"analysis_history:{user_id}", 0, -1)
        history = [AnalysisHistoryItem.parse_raw(item) for item in history_json]
        return {"history": history}
    else:
        return {"history": [], "message": "History not available (Redis not connected)"}

@app.get("/metrics")
async def get_metrics(current_user: UserInDB = Depends(get_current_active_user)):
    """Get system metrics"""
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    metrics = {
        "active_users": len(fake_users_db),
        "model_loaded": detector.best_model is not None,
        "total_predictions": 0,  # In production, track this in a database
        "uptime": "N/A"  # In production, calculate from startup time
    }
    
    if redis_client:
        metrics["redis_connected"] = True
        # Count total predictions from Redis lists
        keys = redis_client.keys("analysis_history:*")
        total_predictions = sum(int(redis_client.llen(key)) for key in keys)
        metrics["total_predictions"] = total_predictions
    else:
        metrics["redis_connected"] = False
    
    return metrics

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

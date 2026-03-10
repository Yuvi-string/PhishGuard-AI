"""
Backend Security Engineer - FastAPI Backend for Phishing Detection

Complete implementation with JWT authentication, role-based access, 
rate limiting, input validation, and PostgreSQL integration.
"""

from datetime import datetime, timedelta
from typing import Optional, List
from enum import Enum
import hashlib
import re
from passlib.context import CryptContext
from jose import JWTError, jwt
from fastapi import FastAPI, HTTPException, Depends, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, validator
import redis
import psycopg2
from psycopg2.extras import RealDictCursor
import os
from contextlib import contextmanager
import logging
from functools import wraps

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Security configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Initialize password context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Initialize FastAPI app
app = FastAPI(
    title="PhishGuardAI - Phishing Detection API",
    description="Secure backend for phishing detection with JWT auth and rate limiting",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure properly in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize security scheme
security = HTTPBearer()

# Initialize Redis for rate limiting
redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    db=0,
    decode_responses=True
)

# Initialize PostgreSQL connection
def get_db_connection():
    """Get database connection"""
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        database=os.getenv("DB_NAME", "phishing_detection"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "postgres"),
        port=os.getenv("DB_PORT", 5432)
    )
    return conn

# Create tables if they don't exist
def initialize_database():
    """Initialize database tables"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL,
            hashed_password VARCHAR(255) NOT NULL,
            role VARCHAR(20) DEFAULT 'user',
            is_active BOOLEAN DEFAULT TRUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    
    # Create scans table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scans (
            id SERIAL PRIMARY KEY,
            user_id INTEGER REFERENCES users(id),
            scan_type VARCHAR(20) NOT NULL,
            input_data TEXT NOT NULL,
            result BOOLEAN NOT NULL,
            confidence FLOAT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    
    # Create indexes
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_scans_user_id ON scans(user_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_scans_created_at ON scans(created_at);")
    
    conn.commit()
    cursor.close()
    conn.close()
    
    # Create default admin user if doesn't exist
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id FROM users WHERE username = %s;",
            ("admin",)
        )
        if not cursor.fetchone():
            hashed_password = pwd_context.hash("admin123")  # Change this in production!
            cursor.execute(
                "INSERT INTO users (username, email, hashed_password, role) VALUES (%s, %s, %s, %s);",
                ("admin", "admin@phishguardai.com", hashed_password, "admin")
            )
            conn.commit()
            logger.info("Created default admin user: admin/admin123")
        cursor.close()
        conn.close()
    except Exception as e:
        logger.error(f"Error creating default admin user: {e}")

# Enums for roles and scan types
class Role(str, Enum):
    USER = "user"
    ADMIN = "admin"
    ANALYST = "analyst"

class ScanType(str, Enum):
    EMAIL = "email"
    URL = "url"

# Pydantic models
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[Role] = None

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(..., pattern=r'^[\w\.-]+@[\w\.-]+\.\w+$')

class UserCreate(UserBase):
    password: str = Field(..., min_length=6)
    role: Role = Role.USER

class UserOut(UserBase):
    id: int
    role: Role
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class EmailScanRequest(BaseModel):
    subject: str = Field(..., min_length=1, max_length=500)
    body: str = Field(..., min_length=1, max_length=5000)

class UrlScanRequest(BaseModel):
    url: str = Field(..., min_length=1, max_length=2000)

class ScanResult(BaseModel):
    id: int
    user_id: int
    scan_type: ScanType
    input_data: str
    result: bool  # True if phishing detected, False otherwise
    confidence: float
    created_at: datetime

# Utility functions
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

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
    """Authenticate user against database"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        cursor.execute(
            "SELECT id, username, hashed_password, role, is_active FROM users WHERE username = %s;",
            (username,)
        )
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if user and verify_password(password, user['hashed_password']):
            return user
        return None
    except Exception as e:
        logger.error(f"Authentication error: {e}")
        return None

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Get current user from JWT token"""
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
        token_data = TokenData(username=username, role=Role(role))
    except JWTError:
        raise credentials_exception
    
    # Verify user exists in database
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute(
        "SELECT id, username, role, is_active FROM users WHERE username = %s;",
        (username,)
    )
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if user is None or not user['is_active']:
        raise credentials_exception
    return user

def get_current_active_user(current_user: dict = Depends(get_current_user)):
    """Get active user"""
    if not current_user['is_active']:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

def check_permissions(required_role: Role):
    """Decorator to check user permissions"""
    def role_checker(current_user: dict = Depends(get_current_active_user)):
        user_role = Role(current_user['role'])
        if user_role != required_role and user_role != Role.ADMIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        return current_user
    return role_checker

def rate_limit(identifier: str, limit: int = 10, window: int = 60):
    """Rate limiting function using Redis"""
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
    """Validate URL format"""
    if not url:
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

def sanitize_input(text: str) -> str:
    """Basic input sanitization"""
    if not text:
        return ""
    
    # Remove potentially dangerous characters/patterns
    sanitized = text.replace('<script', '&lt;script').replace('javascript:', 'javascript&#58;')
    return sanitized

def save_scan_result(user_id: int, scan_type: ScanType, input_data: str, result: bool, confidence: float):
    """Save scan result to database"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO scans (user_id, scan_type, input_data, result, confidence) VALUES (%s, %s, %s, %s, %s) RETURNING id;",
            (user_id, scan_type.value, input_data, result, confidence)
        )
        scan_id = cursor.fetchone()[0]
        conn.commit()
        cursor.close()
        conn.close()
        return scan_id
    except Exception as e:
        logger.error(f"Error saving scan result: {e}")
        return None

def scan_email_for_phishing(subject: str, body: str) -> tuple[bool, float]:
    """
    Simulated email scanning function
    In a real implementation, this would call the trained ML model
    """
    # This is a simulation - in real implementation, call the trained model
    # For demo purposes, we'll use some basic heuristics
    combined_text = f"{subject} {body}".lower()
    
    # Basic phishing indicators
    phishing_indicators = [
        'urgent', 'immediate', 'verify', 'account', 'password', 
        'click', 'free', 'winner', 'prize', 'cash', 'act now',
        'limited time', 'congratulations', 'claim', 'secure',
        'confirm', 'suspicious', 'blocked', 'locked'
    ]
    
    indicator_count = sum(1 for indicator in phishing_indicators if indicator in combined_text)
    
    # Calculate confidence based on indicators
    confidence = min(indicator_count * 0.15, 1.0)
    
    # Determine if phishing (confidence > 0.5)
    is_phishing = confidence > 0.5
    
    return is_phishing, confidence

def scan_url_for_phishing(url: str) -> tuple[bool, float]:
    """
    Simulated URL scanning function
    In a real implementation, this would call the trained ML model
    """
    # This is a simulation - in real implementation, call the trained model
    # For demo purposes, we'll use some basic heuristics
    url_lower = url.lower()
    
    # Basic phishing indicators in URLs
    phishing_patterns = [
        'secure', 'account', 'update', 'confirm', 'verify', 'bank', 'login',
        'signin', 'password', 'paypal', 'amazon', 'microsoft', 'apple',
        'sign-in', 'log-in', 'verification', 'alert', 'suspicious',
        '.tk', '.ml', '.ga', '.cf', '.xyz'  # Suspicious TLDs
    ]
    
    pattern_count = sum(1 for pattern in phishing_patterns if pattern in url_lower)
    
    # Calculate confidence based on patterns
    confidence = min(pattern_count * 0.12, 1.0)
    
    # Additional checks for suspicious URL characteristics
    if len(url) > 100:  # Very long URLs
        confidence += 0.1
    if url.count('.') > 4:  # Many dots
        confidence += 0.1
    if re.search(r'[0-9]{3,}', url):  # Long number sequences
        confidence += 0.1
    
    confidence = min(confidence, 1.0)
    
    # Determine if phishing (confidence > 0.3)
    is_phishing = confidence > 0.3
    
    return is_phishing, confidence

# API Routes
@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    initialize_database()
    logger.info("PhishGuardAI backend started")

@app.post("/token", response_model=Token)
async def login_for_access_token(username: str, password: str):
    """OAuth2 compatible login, get an access token for future requests"""
    user = authenticate_user(username, password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["username"], "role": user["role"]}, 
        expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/users/", response_model=UserOut)
async def create_user(user: UserCreate, current_user: dict = Depends(check_permissions(Role.ADMIN))):
    """Create a new user (admin only)"""
    try:
        # Check if user already exists
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        cursor.execute(
            "SELECT id FROM users WHERE username = %s OR email = %s;",
            (user.username, user.email)
        )
        if cursor.fetchone():
            raise HTTPException(status_code=400, detail="Username or email already registered")
        
        # Create user
        hashed_password = get_password_hash(user.password)
        cursor.execute(
            """INSERT INTO users (username, email, hashed_password, role) 
               VALUES (%s, %s, %s, %s) RETURNING id, username, email, role, is_active, created_at;""",
            (user.username, user.email, hashed_password, user.role.value)
        )
        new_user = cursor.fetchone()
        conn.commit()
        cursor.close()
        conn.close()
        
        return new_user
    except Exception as e:
        logger.error(f"Error creating user: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/users/me", response_model=UserOut)
async def read_users_me(current_user: dict = Depends(get_current_active_user)):
    """Get current user info"""
    # Convert dict to Pydantic model
    return UserOut(
        id=current_user['id'],
        username=current_user['username'],
        email="hidden@example.com",  # In real app, get from DB
        role=Role(current_user['role']),
        is_active=current_user['is_active'],
        created_at=datetime.utcnow()  # In real app, get from DB
    )

@app.post("/scan/email", response_model=ScanResult)
async def scan_email_endpoint(
    request: EmailScanRequest, 
    current_user: dict = Depends(get_current_active_user)
):
    """Scan email for phishing content"""
    # Rate limiting
    client_ip = "127.0.0.1"  # In real app, get from request.client.host
    user_identifier = f"email:{current_user['username']}:{client_ip}"
    
    if not rate_limit(user_identifier, limit=50, window=300):  # 50 requests per 5 minutes
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
    
    # Sanitize inputs
    subject = sanitize_input(request.subject)
    body = sanitize_input(request.body)
    
    # Validate inputs
    if len(subject.strip()) == 0:
        raise HTTPException(status_code=400, detail="Subject cannot be empty")
    
    # Perform scan
    is_phishing, confidence = scan_email_for_phishing(subject, body)
    
    # Save scan result
    scan_id = save_scan_result(
        user_id=current_user['id'],
        scan_type=ScanType.EMAIL,
        input_data=f"Subject: {subject[:100]}...",
        result=is_phishing,
        confidence=confidence
    )
    
    # Log the scan
    logger.info(f"Email scan completed - User: {current_user['username']}, "
                f"Phishing: {is_phishing}, Confidence: {confidence:.2f}")
    
    return ScanResult(
        id=scan_id or 0,
        user_id=current_user['id'],
        scan_type=ScanType.EMAIL,
        input_data=f"Subject: {subject[:100]}...",
        result=is_phishing,
        confidence=confidence,
        created_at=datetime.utcnow()
    )

@app.post("/scan/url", response_model=ScanResult)
async def scan_url_endpoint(
    request: UrlScanRequest, 
    current_user: dict = Depends(get_current_active_user)
):
    """Scan URL for phishing content"""
    # Rate limiting
    client_ip = "127.0.0.1"  # In real app, get from request.client.host
    user_identifier = f"url:{current_user['username']}:{client_ip}"
    
    if not rate_limit(user_identifier, limit=50, window=300):  # 50 requests per 5 minutes
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
    
    # Sanitize and validate URL
    url = request.url.strip()
    
    if not validate_url(url):
        raise HTTPException(status_code=400, detail="Invalid URL format")
    
    # Perform scan
    is_phishing, confidence = scan_url_for_phishing(url)
    
    # Save scan result
    scan_id = save_scan_result(
        user_id=current_user['id'],
        scan_type=ScanType.URL,
        input_data=url,
        result=is_phishing,
        confidence=confidence
    )
    
    # Log the scan
    logger.info(f"URL scan completed - User: {current_user['username']}, "
                f"URL: {url[:50]}..., Phishing: {is_phishing}, Confidence: {confidence:.2f}")
    
    return ScanResult(
        id=scan_id or 0,
        user_id=current_user['id'],
        scan_type=ScanType.URL,
        input_data=url,
        result=is_phishing,
        confidence=confidence,
        created_at=datetime.utcnow()
    )

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"status": "ok", "message": "PhishGuardAI backend is running"}

@app.get("/health")
async def health_check():
    """Detailed health check"""
    # Test database connection
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 1;")
        cursor.fetchone()
        cursor.close()
        conn.close()
        db_status = "connected"
    except Exception:
        db_status = "disconnected"
    
    # Test Redis connection
    try:
        redis_client.ping()
        redis_status = "connected"
    except Exception:
        redis_status = "disconnected"
    
    return {
        "status": "healthy",
        "database": db_status,
        "redis": redis_status,
        "timestamp": datetime.utcnow().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
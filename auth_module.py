"""
Identity Security Architect - Secure Authentication Module

Comprehensive auth module with:
- User registration and login
- JWT + Refresh tokens
- Password hashing (bcrypt)
- MFA-ready structure
"""

from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from enum import Enum
import secrets
import string
from passlib.context import CryptContext
from jose import JWTError, jwt
from fastapi import FastAPI, HTTPException, Depends, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field, validator
import redis
import sqlite3
from contextlib import contextmanager
import os
import logging
from functools import wraps
import hashlib
import base64

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Security configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-super-secret-key-change-in-production")
REFRESH_SECRET_KEY = os.getenv("REFRESH_SECRET_KEY", "your-refresh-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 15  # 15 minutes for access token
REFRESH_TOKEN_EXPIRE_DAYS = 7    # 7 days for refresh token
MFA_CODE_EXPIRE_MINUTES = 5      # 5 minutes for MFA codes

# Initialize password context with bcrypt
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

# Initialize security schemes
security = HTTPBearer()

# Initialize Redis for rate limiting and MFA codes
try:
    redis_client = redis.Redis(
        host=os.getenv("REDIS_HOST", "localhost"),
        port=int(os.getenv("REDIS_PORT", 6379)),
        db=0,
        decode_responses=True
    )
    # Test Redis connection
    redis_client.ping()
    REDIS_AVAILABLE = True
except:
    logger.warning("Redis not available, some features will be disabled")
    redis_client = None
    REDIS_AVAILABLE = False

# Initialize SQLite database
def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect('auth_system.db')
    conn.row_factory = sqlite3.Row  # This enables column access by name
    return conn

# Create tables if they don't exist
def initialize_auth_database():
    """Initialize authentication database tables"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            hashed_password TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            is_active INTEGER DEFAULT 1,
            is_verified INTEGER DEFAULT 0,
            mfa_enabled INTEGER DEFAULT 0,
            mfa_secret TEXT,
            failed_login_attempts INTEGER DEFAULT 0,
            locked_until DATETIME,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
    """)
    
    # Create refresh tokens table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS refresh_tokens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            token TEXT NOT NULL UNIQUE,
            expires_at DATETIME NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
    """)
    
    # Create MFA attempts table (for rate limiting MFA attempts)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS mfa_attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            code TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
    """)
    
    # Create indexes
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_refresh_tokens_token ON refresh_tokens(token);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_refresh_tokens_user_id ON refresh_tokens(user_id);")
    
    conn.commit()
    cursor.close()
    conn.close()
    
    # Create default admin user if doesn't exist
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id FROM users WHERE username = ?;",
            ("admin",)
        )
        if not cursor.fetchone():
            hashed_password = pwd_context.hash("SecurePass123!")  # Strong default password
            cursor.execute(
                "INSERT INTO users (username, email, hashed_password, role, is_verified) VALUES (?, ?, ?, ?, ?);",
                ("admin", "admin@phishguardai.com", hashed_password, "admin", 1)
            )
            conn.commit()
            logger.info("Created default admin user: admin/SecurePass123!")
        cursor.close()
        conn.close()
    except Exception as e:
        logger.error(f"Error creating default admin user: {e}")

# Enums for roles and statuses
class Role(str, Enum):
    USER = "user"
    ADMIN = "admin"
    MODERATOR = "moderator"

class AuthStatus(str, Enum):
    SUCCESS = "success"
    PENDING_MFA = "pending_mfa"
    LOCKED = "locked"
    INVALID_CREDENTIALS = "invalid_credentials"

# Pydantic models
class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str
    expires_in: int

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[Role] = None

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(..., pattern=r'^[\w\.-]+@[\w\.-]+\.\w+$')

class UserRegistration(UserBase):
    password: str = Field(..., min_length=8)  # Require stronger passwords
    confirm_password: str

    @validator('password')
    def validate_password_strength(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        
        has_upper = any(c.isupper() for c in v)
        has_lower = any(c.islower() for c in v)
        has_digit = any(c.isdigit() for c in v)
        has_special = any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in v)
        
        if not (has_upper and has_lower and has_digit and has_special):
            raise ValueError('Password must contain uppercase, lowercase, digit, and special character')
        
        return v

    @validator('confirm_password')
    def passwords_match(cls, v, values):
        if 'password' in values and v != values['password']:
            raise ValueError('Passwords do not match')
        return v

class UserLogin(BaseModel):
    username: str
    password: str
    mfa_code: Optional[str] = None  # For MFA-enabled accounts

class UserOut(BaseModel):
    id: int
    username: str
    email: str
    role: Role
    is_active: bool
    is_verified: bool
    mfa_enabled: bool
    created_at: datetime

    class Config:
        from_attributes = True

class MFASetupResponse(BaseModel):
    secret: str
    qr_code_url: str
    recovery_codes: list[str]

class MFACodeVerify(BaseModel):
    code: str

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
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def create_refresh_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, REFRESH_SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_access_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        token_type = payload.get("type")
        if token_type != "access":
            raise JWTError("Invalid token type")
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

def verify_refresh_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, REFRESH_SECRET_KEY, algorithms=[ALGORITHM])
        token_type = payload.get("type")
        if token_type != "refresh":
            raise JWTError("Invalid token type")
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
        )

def generate_mfa_secret() -> str:
    """Generate a random MFA secret"""
    return base64.b32encode(secrets.token_bytes(20)).decode()

def generate_recovery_codes(count: int = 10) -> list[str]:
    """Generate recovery codes for MFA"""
    codes = []
    for _ in range(count):
        code = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(8))
        codes.append(code)
    return codes

def rate_limit_login(identifier: str, limit: int = 5, window: int = 900) -> bool:  # 15 minutes
    """Rate limiting for login attempts"""
    if not REDIS_AVAILABLE:
        return True  # Skip rate limiting if Redis unavailable
    
    key = f"login_attempts:{identifier}"
    current = redis_client.get(key)
    
    if current is None:
        redis_client.setex(key, window, 1)
        return True
    
    current_attempts = int(current)
    if current_attempts >= limit:
        return False
    
    redis_client.incr(key)
    return True

def increment_failed_login(user_id: int):
    """Increment failed login attempts for a user"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get current failed attempts
        cursor.execute(
            "SELECT failed_login_attempts FROM users WHERE id = ?;",
            (user_id,)
        )
        result = cursor.fetchone()
        
        if result:
            failed_attempts = result['failed_login_attempts'] + 1
            
            # Lock account if too many failed attempts
            if failed_attempts >= 5:
                lock_until = datetime.utcnow() + timedelta(minutes=30)  # Lock for 30 minutes
                cursor.execute(
                    "UPDATE users SET failed_login_attempts = ?, locked_until = ? WHERE id = ?;",
                    (failed_attempts, lock_until, user_id)
                )
            else:
                cursor.execute(
                    "UPDATE users SET failed_login_attempts = ? WHERE id = ?;",
                    (failed_attempts, user_id)
                )
            
            conn.commit()
        
        cursor.close()
        conn.close()
    except Exception as e:
        logger.error(f"Error incrementing failed login attempts: {e}")

def reset_failed_login(user_id: int):
    """Reset failed login attempts for a user"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE users SET failed_login_attempts = 0, locked_until = NULL WHERE id = ?;",
            (user_id,)
        )
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        logger.error(f"Error resetting failed login attempts: {e}")

def is_account_locked(user_id: int) -> bool:
    """Check if account is locked"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT locked_until FROM users WHERE id = ?;",
            (user_id,)
        )
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if result and result['locked_until']:
            locked_until = datetime.fromisoformat(result['locked_until'])
            return datetime.utcnow() < locked_until
        
        return False
    except Exception as e:
        logger.error(f"Error checking account lock status: {e}")
        return False

def authenticate_user(username: str, password: str) -> Optional[dict]:
    """Authenticate user against database"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, username, hashed_password, role, is_active, is_verified, mfa_enabled FROM users WHERE username = ? OR email = ?;",
            (username, username)
        )
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if user and verify_password(password, user['hashed_password']):
            return dict(user)
        return None
    except Exception as e:
        logger.error(f"Authentication error: {e}")
        return None

def store_refresh_token(user_id: int, token: str, expires_at: datetime):
    """Store refresh token in database"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO refresh_tokens (user_id, token, expires_at) VALUES (?, ?, ?);",
            (user_id, token, expires_at)
        )
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        logger.error(f"Error storing refresh token: {e}")

def validate_refresh_token_in_db(token: str) -> bool:
    """Validate refresh token exists in database and hasn't expired"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT expires_at FROM refresh_tokens WHERE token = ?;",
            (token,)
        )
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if result:
            expires_at = datetime.fromisoformat(result['expires_at'])
            return datetime.utcnow() < expires_at
        
        return False
    except Exception as e:
        logger.error(f"Error validating refresh token in DB: {e}")
        return False

def revoke_refresh_token(token: str):
    """Revoke a refresh token"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM refresh_tokens WHERE token = ?;",
            (token,)
        )
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        logger.error(f"Error revoking refresh token: {e}")

def get_current_user_from_token(token: str) -> dict:
    """Get current user from JWT token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    payload = verify_access_token(token)
    username: str = payload.get("sub")
    role: str = payload.get("role")
    
    if username is None or role is None:
        raise credentials_exception
    
    # Verify user exists in database
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, username, role, is_active FROM users WHERE username = ?;",
        (username,)
    )
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if user is None or not user['is_active']:
        raise credentials_exception
    
    return dict(user)

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """Get current user from JWT token"""
    return get_current_user_from_token(credentials.credentials)

def get_current_active_user(current_user: dict = Depends(get_current_user)) -> dict:
    """Get active user"""
    if not current_user['is_active']:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

# FastAPI app for auth module
auth_app = FastAPI(
    title="PhishGuardAI - Authentication Service",
    description="Secure authentication module with JWT, refresh tokens, and MFA support",
    version="1.0.0"
)

@auth_app.on_event("startup")
async def startup_event():
    """Initialize auth database on startup"""
    initialize_auth_database()
    logger.info("PhishGuardAI authentication module started")

@auth_app.post("/register", response_model=UserOut)
async def register_user(user: UserRegistration):
    """Register a new user"""
    try:
        # Check if user already exists
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id FROM users WHERE username = ? OR email = ?;",
            (user.username, user.email)
        )
        if cursor.fetchone():
            raise HTTPException(status_code=400, detail="Username or email already registered")
        
        # Create user
        hashed_password = get_password_hash(user.password)
        cursor.execute(
            """INSERT INTO users (username, email, hashed_password) 
               VALUES (?, ?, ?);""",
            (user.username, user.email, hashed_password)
        )
        user_id = cursor.lastrowid
        conn.commit()
        cursor.close()
        conn.close()
        
        # Return the created user
        return UserOut(
            id=user_id,
            username=user.username,
            email=user.email,
            role=Role.USER,
            is_active=True,
            is_verified=False,
            mfa_enabled=False,
            created_at=datetime.utcnow()
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error registering user: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@auth_app.post("/login", response_model=Token)
async def login_user(login_data: UserLogin):
    """Login user and return access/refresh tokens"""
    # Rate limiting for IP
    client_ip = "127.0.0.1"  # In real app, get from request.client.host
    ip_identifier = f"ip:{client_ip}"
    
    if not rate_limit_login(ip_identifier):
        raise HTTPException(status_code=429, detail="Too many login attempts from this IP")
    
    # Authenticate user
    user = authenticate_user(login_data.username, login_data.password)
    
    if not user:
        # Rate limiting for username
        username_identifier = f"user:{login_data.username}"
        if not rate_limit_login(username_identifier):
            raise HTTPException(status_code=429, detail="Too many login attempts for this user")
        
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Check if account is locked
    if is_account_locked(user['id']):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account is temporarily locked due to multiple failed login attempts",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Check if MFA is enabled and code is required
    if user['mfa_enabled']:
        if not login_data.mfa_code:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="MFA code required",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Here we would validate the MFA code
        # For now, we'll simulate MFA validation (in a real implementation, this would validate the TOTP code)
        # For demonstration, we'll accept any 6-digit code
        if not (login_data.mfa_code.isdigit() and len(login_data.mfa_code) == 6):
            increment_failed_login(user['id'])
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid MFA code",
                headers={"WWW-Authenticate": "Bearer"},
            )
    
    # Reset failed login attempts on successful login
    reset_failed_login(user['id'])
    
    # Create tokens
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    refresh_token_expires = timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    
    access_token = create_access_token(
        data={"sub": user["username"], "role": user["role"]},
        expires_delta=access_token_expires
    )
    
    refresh_token = create_refresh_token(
        data={"sub": user["username"], "user_id": user["id"]},
        expires_delta=refresh_token_expires
    )
    
    # Store refresh token in database
    expires_at = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    store_refresh_token(user['id'], refresh_token, expires_at)
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }

@auth_app.post("/refresh", response_model=Token)
async def refresh_access_token(refresh_request: RefreshTokenRequest):
    """Refresh access token using refresh token"""
    # Verify refresh token
    payload = verify_refresh_token(refresh_request.refresh_token)
    
    # Validate refresh token in database
    if not validate_refresh_token_in_db(refresh_request.refresh_token):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
        )
    
    # Get user info
    user_id = payload.get("user_id")
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT username, role, is_active FROM users WHERE id = ?;",
        (user_id,)
    )
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if not user or not user['is_active']:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
        )
    
    # Create new tokens
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    refresh_token_expires = timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    
    access_token = create_access_token(
        data={"sub": user["username"], "role": user["role"]},
        expires_delta=access_token_expires
    )
    
    new_refresh_token = create_refresh_token(
        data={"sub": user["username"], "user_id": user["id"]},
        expires_delta=refresh_token_expires
    )
    
    # Revoke old refresh token and store new one
    revoke_refresh_token(refresh_request.refresh_token)
    expires_at = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    store_refresh_token(user_id, new_refresh_token, expires_at)
    
    return {
        "access_token": access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }

@auth_app.post("/logout")
async def logout_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Logout user by revoking refresh token"""
    # In a real implementation, you would extract the refresh token from the request
    # and revoke it. For this example, we'll just return a success message
    # since we don't have the refresh token in the authorization header
    return {"message": "Logged out successfully"}

@auth_app.get("/profile", response_model=UserOut)
async def get_profile(current_user: dict = Depends(get_current_active_user)):
    """Get current user profile"""
    return UserOut(
        id=current_user['id'],
        username=current_user['username'],
        email="hidden@example.com",  # In real app, get from DB
        role=Role(current_user['role']),
        is_active=current_user['is_active'],
        is_verified=True,  # In real app, get from DB
        mfa_enabled=False,  # In real app, get from DB
        created_at=datetime.utcnow()
    )

@auth_app.post("/mfa/setup")
async def setup_mfa(current_user: dict = Depends(get_current_active_user)):
    """Setup MFA for user"""
    try:
        # Generate MFA secret and recovery codes
        secret = generate_mfa_secret()
        recovery_codes = generate_recovery_codes()
        
        # In a real implementation, you would:
        # 1. Store the secret in the database
        # 2. Generate a QR code URL for the authenticator app
        # 3. Store recovery codes securely
        
        # For now, we'll just return the secret and recovery codes
        # (In production, never return the secret directly)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE users SET mfa_secret = ? WHERE id = ?;",
            (secret, current_user['id'])
        )
        conn.commit()
        cursor.close()
        conn.close()
        
        # Generate QR code URL (simplified - in reality you'd use a library like qrcode)
        qr_code_url = f"https://chart.googleapis.com/chart?chs=200x200&chld=M|0&cht=qr&chl=otpauth://totp/PhishGuardAI:{current_user['username']}%3Fsecret%3D{secret}%26issuer%3DPhishGuardAI"
        
        return MFASetupResponse(
            secret=secret,  # Only for demo - don't return secret in production!
            qr_code_url=qr_code_url,
            recovery_codes=recovery_codes
        )
    except Exception as e:
        logger.error(f"Error setting up MFA: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@auth_app.post("/mfa/enable")
async def enable_mfa(
    mfa_data: MFACodeVerify,
    current_user: dict = Depends(get_current_active_user)
):
    """Enable MFA after verifying the code"""
    try:
        # In a real implementation, you would verify the TOTP code
        # against the stored secret. For now, we'll just enable MFA
        # if a 6-digit code is provided
        
        if not (mfa_data.code.isdigit() and len(mfa_data.code) == 6):
            raise HTTPException(status_code=400, detail="Invalid MFA code format")
        
        # Enable MFA for the user
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE users SET mfa_enabled = 1 WHERE id = ?;",
            (current_user['id'],)
        )
        conn.commit()
        cursor.close()
        conn.close()
        
        return {"message": "MFA enabled successfully"}
    except Exception as e:
        logger.error(f"Error enabling MFA: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@auth_app.post("/mfa/disable")
async def disable_mfa(
    mfa_data: MFACodeVerify,
    current_user: dict = Depends(get_current_active_user)
):
    """Disable MFA after verifying the code"""
    try:
        # In a real implementation, you would verify the TOTP code
        # against the stored secret. For now, we'll just disable MFA
        # if a 6-digit code is provided
        
        if not (mfa_data.code.isdigit() and len(mfa_data.code) == 6):
            raise HTTPException(status_code=400, detail="Invalid MFA code format")
        
        # Disable MFA for the user
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE users SET mfa_enabled = 0, mfa_secret = NULL WHERE id = ?;",
            (current_user['id'],)
        )
        conn.commit()
        cursor.close()
        conn.close()
        
        return {"message": "MFA disabled successfully"}
    except Exception as e:
        logger.error(f"Error disabling MFA: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@auth_app.get("/health")
async def auth_health_check():
    """Authentication module health check"""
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
    redis_status = "disconnected" if not REDIS_AVAILABLE else "connected"
    
    return {
        "status": "healthy",
        "database": db_status,
        "redis": redis_status,
        "timestamp": datetime.utcnow().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(auth_app, host="0.0.0.0", port=8001)
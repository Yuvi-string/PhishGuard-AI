# PhishGuardAI Backend - Complete Security Implementation

## Overview
A comprehensive FastAPI backend for phishing detection featuring JWT authentication, role-based access control, rate limiting, input validation, and database integration.

## Features

### ✅ JWT Authentication
- Secure token-based authentication using JWT
- Token expiration (30 minutes by default)
- Password hashing with pbkdf2_sha256
- Secure token creation and validation

### ✅ Role-Based Access Control
- Three user roles: USER, ADMIN, ANALYST
- Permission-based endpoint access
- Admin-only user creation
- Role validation on protected endpoints

### ✅ Phishing Detection Endpoints
- `/scan/email` - Scan email content for phishing indicators
- `/scan/url` - Scan URLs for phishing indicators
- Input validation and sanitization
- Detailed response with confidence scores

### ✅ Rate Limiting
- Redis-based rate limiting (with graceful fallback when Redis unavailable)
- Configurable limits per user/IP
- Prevents abuse and API flooding

### ✅ Input Validation & Sanitization
- Pydantic models for request validation
- URL format validation using regex
- Input sanitization to prevent injection
- Size limits for input fields

### ✅ SQLite Integration
- Complete database schema with users and scans tables
- User management functionality
- Scan history logging
- Connection handling with proper cleanup

## API Endpoints

### Authentication
- `POST /token` - Get authentication token (OAuth2 password flow)
- `GET /users/me` - Get current user info

### User Management (Admin Only)
- `POST /users/` - Create new user

### Phishing Detection
- `POST /scan/email` - Scan email for phishing
- `POST /scan/url` - Scan URL for phishing

### Health Check
- `GET /` - Basic health check
- `GET /health` - Detailed health check

## Security Features

### Authentication Flow
1. User authenticates with username/password via OAuth2 form
2. Server validates credentials against database
3. JWT token is issued with role information
4. Token is used for subsequent requests

### Rate Limiting
- Per-user and per-IP rate limiting
- Configurable limits (default: 50 requests/5 minutes)
- Redis-based counter system (optional)

### Input Validation
- Request body validation with Pydantic
- URL format validation using regex
- Input sanitization to prevent XSS
- Size limits to prevent DoS

## Database Schema

### Users Table
```sql
id (INTEGER PRIMARY KEY AUTOINCREMENT)
username (TEXT UNIQUE NOT NULL)
email (TEXT UNIQUE NOT NULL)
hashed_password (TEXT NOT NULL)
role (TEXT DEFAULT 'user')
is_active (INTEGER DEFAULT 1)
created_at (DATETIME DEFAULT CURRENT_TIMESTAMP)
```

### Scans Table
```sql
id (INTEGER PRIMARY KEY AUTOINCREMENT)
user_id (INTEGER REFERENCES users(id))
scan_type (TEXT NOT NULL)
input_data (TEXT NOT NULL)
result (INTEGER NOT NULL)
confidence (REAL NOT NULL)
created_at (DATETIME DEFAULT CURRENT_TIMESTAMP)
```

## Environment Variables

Optional environment variables:
```
SECRET_KEY=your-super-secret-key-change-in-production
REDIS_HOST=localhost
REDIS_PORT=6379
```

## Usage

### Starting the Backend
```bash
python -m uvicorn backend_sqlite:app --host 0.0.0.0 --port 8000
```

### Getting an Authentication Token
```bash
curl -X POST "http://localhost:8000/token" \
     -d "username=admin" \
     -d "password=admin123!"
```

### Scanning an Email
```bash
curl -X POST "http://localhost:8000/scan/email" \
     -H "Authorization: Bearer YOUR_JWT_TOKEN" \
     -H "Content-Type: application/json" \
     -d '{"subject": "Urgent: Verify Account", "body": "Please verify your account immediately..."}'
```

### Scanning a URL
```bash
curl -X POST "http://localhost:8000/scan/url" \
     -H "Authorization: Bearer YOUR_JWT_TOKEN" \
     -H "Content-Type: application/json" \
     -d '{"url": "https://suspicious-site.com/login"}'
```

## Dependencies

- FastAPI - Web framework
- Pydantic - Data validation
- python-jose - JWT handling
- passlib - Password hashing
- redis - Rate limiting (optional)
- sqlite3 - Database (built-in Python module)

## Security Measures

1. **Input Sanitization**: All inputs are sanitized to prevent injection attacks
2. **Authentication**: JWT tokens required for all protected endpoints
3. **Authorization**: Role-based access control for sensitive operations
4. **Rate Limiting**: Prevents API abuse and DoS attacks
5. **Password Security**: pbkdf2_sha256 hashing with salt
6. **Database Security**: Parameterized queries to prevent SQL injection
7. **Transport Security**: HTTPS recommended in production

## Default Credentials

- Username: `admin`
- Password: `admin123!`

**Important**: Change these credentials in production!

## Error Handling

- Standard HTTP status codes
- Descriptive error messages
- Rate limit exceeded (429)
- Unauthorized access (401)
- Forbidden access (403)
- Validation errors (422)

## Production Considerations

1. Use HTTPS with SSL certificates
2. Set strong SECRET_KEY environment variable
3. Configure proper CORS settings
4. Set up Redis for rate limiting
5. Use environment variables for all sensitive data
6. Implement proper logging and monitoring
7. Set up backup procedures for the database
8. Change default admin credentials
# PhishGuardAI Backend - Complete Implementation

## Overview
A secure FastAPI backend for phishing detection with JWT authentication, role-based access, rate limiting, and PostgreSQL integration.

## Features Implemented

### ✅ JWT Authentication
- Secure token-based authentication
- Token expiration (30 minutes by default)
- Password hashing with bcrypt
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
- Redis-based rate limiting
- Configurable limits per user/IP
- Prevents abuse and API flooding

### ✅ Input Validation & Sanitization
- Pydantic models for request validation
- URL format validation
- Input sanitization to prevent injection
- Size limits for input fields

### ✅ PostgreSQL Integration
- Complete database schema
- User management tables
- Scan history logging
- Connection pooling ready

## API Endpoints

### Authentication
- `POST /token` - Get authentication token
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
1. User authenticates with username/password
2. Server validates credentials against database
3. JWT token is issued with role information
4. Token is used for subsequent requests

### Rate Limiting
- Per-user and per-IP rate limiting
- Configurable limits (default: 50 requests/5 minutes)
- Redis-based counter system

### Input Validation
- Request body validation with Pydantic
- URL format validation using regex
- Input sanitization to prevent XSS
- Size limits to prevent DoS

## Database Schema

### Users Table
```sql
id (SERIAL PRIMARY KEY)
username (VARCHAR UNIQUE)
email (VARCHAR UNIQUE)
hashed_password (VARCHAR)
role (VARCHAR DEFAULT 'user')
is_active (BOOLEAN DEFAULT TRUE)
created_at (TIMESTAMP DEFAULT CURRENT_TIMESTAMP)
```

### Scans Table
```sql
id (SERIAL PRIMARY KEY)
user_id (INTEGER REFERENCES users.id)
scan_type (VARCHAR)
input_data (TEXT)
result (BOOLEAN)
confidence (FLOAT)
created_at (TIMESTAMP DEFAULT CURRENT_TIMESTAMP)
```

## Environment Variables

Required environment variables:
```
SECRET_KEY=your-super-secret-key-change-in-production
DB_HOST=localhost
DB_NAME=phishing_detection
DB_USER=postgres
DB_PASSWORD=postgres
DB_PORT=5432
REDIS_HOST=localhost
REDIS_PORT=6379
```

## Usage

### Starting the Backend
```bash
python start_backend.py
```

Or directly with uvicorn:
```bash
uvicorn backend_main:app --host 0.0.0.0 --port 8000
```

### Getting an Authentication Token
```bash
curl -X POST "http://localhost:8000/token" \
     -d "username=admin" \
     -d "password=admin123"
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
- redis - Rate limiting
- psycopg2-binary - PostgreSQL driver
- bcrypt - Password hashing algorithm

## Security Measures

1. **Input Sanitization**: All inputs are sanitized to prevent injection attacks
2. **Authentication**: JWT tokens required for all protected endpoints
3. **Authorization**: Role-based access control for sensitive operations
4. **Rate Limiting**: Prevents API abuse and DoS attacks
5. **Password Security**: bcrypt hashing with salt
6. **Database Security**: Parameterized queries to prevent SQL injection
7. **Transport Security**: HTTPS recommended in production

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
4. Set up PostgreSQL with proper user permissions
5. Configure Redis with authentication
6. Use environment variables for all sensitive data
7. Implement proper logging and monitoring
8. Set up backup procedures for the database
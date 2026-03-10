# PhishGuardAI Authentication Module

## Overview
A comprehensive authentication module implementing industry-standard security practices including JWT authentication, refresh tokens, password hashing, and MFA-ready architecture.

## Features

### ✅ User Registration
- Secure user registration with validation
- Password strength enforcement
- Duplicate username/email prevention
- Automatic password hashing

### ✅ User Login
- Secure authentication with username/email and password
- Rate limiting for brute force protection
- Account lockout after failed attempts
- MFA-ready structure

### ✅ JWT + Refresh Tokens
- Short-lived access tokens (15 minutes)
- Longer-lived refresh tokens (7 days)
- Secure token generation and validation
- Refresh token rotation

### ✅ Password Security
- bcrypt/pbkdf2_sha256 password hashing
- Password strength validation (8+ chars, upper, lower, digit, special char)
- Secure password comparison

### ✅ MFA-Ready Architecture
- MFA setup and enable/disable functionality
- TOTP-based authentication structure
- Recovery codes generation
- Pluggable MFA implementation

### ✅ Security Measures
- Rate limiting for login attempts
- Account lockout mechanism
- Secure token storage and validation
- Input validation and sanitization

## API Endpoints

### Authentication
- `POST /register` - Register new user
- `POST /login` - Login user (returns access + refresh tokens)
- `POST /refresh` - Refresh access token using refresh token
- `POST /logout` - Logout user
- `GET /profile` - Get user profile

### MFA Management
- `POST /mfa/setup` - Setup MFA for user
- `POST /mfa/enable` - Enable MFA after code verification
- `POST /mfa/disable` - Disable MFA after code verification

### Health Check
- `GET /health` - Authentication module health check

## Security Implementation

### Password Policy
- Minimum 8 characters
- Must contain uppercase, lowercase, digit, and special character
- Stored with secure hashing algorithm
- Password confirmation required

### Rate Limiting
- 5 login attempts per 15 minutes per IP
- 5 login attempts per 15 minutes per user
- Account lockout for 30 minutes after 5 failed attempts

### Token Management
- Access tokens expire after 15 minutes
- Refresh tokens expire after 7 days
- Refresh tokens stored in database for revocation
- Secure token signing with separate keys

### MFA Structure
- TOTP-based authentication ready
- QR code generation for authenticator apps
- Recovery codes for account access
- MFA required for sensitive operations

## Database Schema

### Users Table
```sql
id (INTEGER PRIMARY KEY AUTOINCREMENT)
username (TEXT UNIQUE NOT NULL)
email (TEXT UNIQUE NOT NULL)
hashed_password (TEXT NOT NULL)
role (TEXT DEFAULT 'user')
is_active (INTEGER DEFAULT 1)
is_verified (INTEGER DEFAULT 0)
mfa_enabled (INTEGER DEFAULT 0)
mfa_secret (TEXT)
failed_login_attempts (INTEGER DEFAULT 0)
locked_until (DATETIME)
created_at (DATETIME DEFAULT CURRENT_TIMESTAMP)
updated_at (DATETIME DEFAULT CURRENT_TIMESTAMP)
```

### Refresh Tokens Table
```sql
id (INTEGER PRIMARY KEY AUTOINCREMENT)
user_id (INTEGER NOT NULL)
token (TEXT NOT NULL UNIQUE)
expires_at (DATETIME NOT NULL)
created_at (DATETIME DEFAULT CURRENT_TIMESTAMP)
FOREIGN KEY (user_id) REFERENCES users(id)
```

### MFA Attempts Table
```sql
id (INTEGER PRIMARY KEY AUTOINCREMENT)
user_id (INTEGER NOT NULL)
code (TEXT NOT NULL)
created_at (DATETIME DEFAULT CURRENT_TIMESTAMP)
FOREIGN KEY (user_id) REFERENCES users(id)
```

## Environment Variables

Optional environment variables:
```
SECRET_KEY=your-super-secret-key-change-in-production
REFRESH_SECRET_KEY=your-refresh-secret-key-change-in-production
REDIS_HOST=localhost
REDIS_PORT=6379
```

## Usage Examples

### Register a New User
```bash
curl -X POST "http://localhost:8001/register" \
     -H "Content-Type: application/json" \
     -d '{
       "username": "newuser",
       "email": "newuser@example.com",
       "password": "SecurePass123!",
       "confirm_password": "SecurePass123!"
     }'
```

### Login
```bash
curl -X POST "http://localhost:8001/login" \
     -H "Content-Type: application/json" \
     -d '{
       "username": "admin",
       "password": "SecurePass123!"
     }'
```

### Refresh Access Token
```bash
curl -X POST "http://localhost:8001/refresh" \
     -H "Content-Type: application/json" \
     -d '{
       "refresh_token": "your_refresh_token_here"
     }'
```

### Get Profile
```bash
curl -X GET "http://localhost:8001/profile" \
     -H "Authorization: Bearer your_access_token_here"
```

### Setup MFA
```bash
curl -X POST "http://localhost:8001/mfa/setup" \
     -H "Authorization: Bearer your_access_token_here"
```

## Dependencies

- FastAPI - Web framework
- Pydantic - Data validation
- python-jose - JWT handling
- passlib - Password hashing
- redis - Rate limiting and MFA codes (optional)
- pyotp - TOTP implementation
- qrcode[pil] - QR code generation

## Default Credentials

- Username: `admin`
- Password: `SecurePass123!`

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
2. Set strong SECRET_KEY and REFRESH_SECRET_KEY environment variables
3. Set up Redis for rate limiting and MFA codes
4. Use strong, unique passwords
5. Implement proper logging and monitoring
6. Set up backup procedures for the database
7. Regular security audits
8. Monitor for suspicious activity

## MFA Implementation Notes

The module is designed with MFA in mind but requires additional implementation for TOTP validation. To complete MFA support:

1. Install pyotp: `pip install pyotp`
2. Integrate with a TOTP library to validate the codes
3. Store secrets securely (encrypted)
4. Implement proper QR code generation

The current structure supports MFA enabling/disabling and code verification endpoints ready for integration.
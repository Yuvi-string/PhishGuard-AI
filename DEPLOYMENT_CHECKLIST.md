# PhishGuardAI Deployment Checklist

## Pre-Deployment Checklist

### ✅ Environment Setup
- [ ] Python 3.8+ installed on target server
- [ ] Node.js 16+ installed for frontend
- [ ] PostgreSQL database accessible (or SQLite for testing)
- [ ] Redis server running (optional but recommended)
- [ ] Firewall rules configured for ports 8000 (backend) and 3000 (frontend)

### ✅ Security Configuration
- [ ] Strong SECRET_KEY generated and secured
- [ ] Strong REFRESH_SECRET_KEY generated and secured
- [ ] Database credentials properly configured
- [ ] SSL certificates obtained (Let's Encrypt or commercial)
- [ ] API keys for external services acquired and secured

### ✅ Code Preparation
- [ ] Latest code pulled from repository
- [ ] All dependencies installed and verified
- [ ] Database migrations applied
- [ ] Static files collected (for frontend)
- [ ] Environment variables properly set

## Production Deployment Steps

### 1. Backend Deployment
```bash
# 1. Clone/update repository
git pull origin main

# 2. Install/update dependencies
pip install -r requirements.txt

# 3. Set environment variables
export SECRET_KEY="your_production_secret_key"
export DATABASE_URL="postgresql://user:pass@host:port/dbname"
export REDIS_URL="redis://host:port"

# 4. Initialize database
python -c "from auth_module import initialize_auth_database; initialize_auth_database()"

# 5. Start backend service
nohup python -m uvicorn backend_sqlite:app --host 0.0.0.0 --port 8000 &
```

### 2. Frontend Deployment
```bash
# 1. Navigate to frontend directory
cd frontend_dashboard

# 2. Install dependencies
npm install

# 3. Build for production
npm run build

# 4. Start production server
npm run start
```

### 3. Reverse Proxy Configuration (Nginx)
```nginx
# /etc/nginx/sites-available/phishguardai
server {
    listen 80;
    server_name your-domain.com;
    
    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl;
    server_name your-domain.com;
    
    ssl_certificate /path/to/certificate.crt;
    ssl_certificate_key /path/to/private.key;
    
    # Backend API proxy
    location /api/ {
        proxy_pass http://localhost:8000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    # Frontend static files
    location / {
        proxy_pass http://localhost:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

### 4. Process Management (Supervisor)
```ini
# /etc/supervisor/conf.d/phishguardai.conf
[program:phishguardai-backend]
command=/path/to/venv/bin/python -m uvicorn backend_sqlite:app --host 0.0.0.0 --port 8000
directory=/path/to/phishguardai
user=www-data
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/phishguardai/backend.log

[program:phishguardai-frontend]
command=/usr/bin/npm run start
directory=/path/to/phishguardai/frontend_dashboard
user=www-data
autostart=true
autorestart=true
environment=NODE_ENV=production
redirect_stderr=true
stdout_logfile=/var/log/phishguardai/frontend.log
```

## Post-Deployment Verification

### ✅ Service Health Checks
- [ ] Backend API accessible at `https://your-domain.com/api/health`
- [ ] Frontend dashboard loads at `https://your-domain.com/`
- [ ] Login functionality works
- [ ] Email scanning works
- [ ] URL scanning works
- [ ] PDF report generation works

### ✅ Security Verification
- [ ] HTTPS is enforced (HTTP redirects to HTTPS)
- [ ] API endpoints require authentication
- [ ] Rate limiting is functioning
- [ ] Database connections are secure
- [ ] API keys are properly secured

### ✅ Performance Testing
- [ ] Page load times under 3 seconds
- [ ] API response times under 1 second
- [ ] Concurrent user testing successful
- [ ] Memory usage within acceptable limits
- [ ] CPU usage within acceptable limits

## Monitoring and Maintenance

### ✅ Monitoring Setup
- [ ] Log aggregation configured (ELK stack, Datadog, etc.)
- [ ] Uptime monitoring enabled
- [ ] Performance monitoring configured
- [ ] Security alerts set up
- [ ] Database backup scheduled

### ✅ Backup Procedures
- [ ] Database backup script created
- [ ] Backup frequency established (daily/hourly)
- [ ] Backup retention policy defined
- [ ] Restore procedure documented
- [ ] Backup testing schedule established

### ✅ Update Procedures
- [ ] Update deployment script created
- [ ] Rollback procedure documented
- [ ] Staging environment for testing updates
- [ ] Automated testing before production deployment
- [ ] Change management process established

## Emergency Procedures

### ✅ Incident Response
- [ ] Contact information for key personnel
- [ ] Escalation procedures documented
- [ ] System rollback procedure
- [ ] Data recovery plan
- [ ] Communication plan for stakeholders

### ✅ Common Issue Resolution
- [ ] Service restart procedures
- [ ] Log analysis guides
- [ ] Database recovery steps
- [ ] SSL certificate renewal process
- [ ] API key rotation procedure

## Compliance and Documentation

### ✅ Security Documentation
- [ ] Security audit reports
- [ ] Penetration testing results
- [ ] Compliance documentation
- [ ] Privacy policy
- [ ] Terms of service

### ✅ Operational Documentation
- [ ] System architecture diagrams
- [ ] Deployment procedures
- [ ] Maintenance schedules
- [ ] User guides
- [ ] Administrator manuals

---

**Deployment Status:** Not Started
**Last Updated:** [Date]
**Deployed By:** [Person/Team]
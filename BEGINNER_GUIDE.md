# PhishGuardAI - Beginner's Guide

Welcome to PhishGuardAI! This guide will walk you through everything you need to know to get started with our phishing detection system.

## 🎯 What is PhishGuardAI?

Think of PhishGuardAI as your digital security guard. Just like a security guard protects a building, PhishGuardAI protects you from dangerous emails and websites that try to steal your information.

### What it does:
- **Checks emails** for suspicious content
- **Analyzes websites** for potential threats  
- **Gives you instant warnings** when something looks dangerous
- **Creates reports** you can share with your IT team

## 🚀 Quick Start (5 Minutes)

### Step 1: Install Python
If you don't have Python installed:
1. Go to [python.org](https://python.org)
2. Download Python 3.8 or newer
3. Install it (make sure to check "Add to PATH")

### Step 2: Download PhishGuardAI
```bash
# Download the project files
# (You should already have them if you're reading this!)
```

### Step 3: Install Dependencies
Open Command Prompt or Terminal and run:
```bash
# Navigate to the project folder
cd path/to/phishguardai

# Install required packages
pip install -r requirements.txt
```

### Step 4: Start the System
```bash
# Start the backend (security engine)
python start_backend.py

# In another window, start the dashboard
cd frontend_dashboard
npm install
npm run dev
```

That's it! Visit `http://localhost:3000` in your browser.

## 🔍 How to Use PhishGuardAI

### Checking an Email
1. Click "Scan Email" on the dashboard
2. Paste the suspicious email content
3. Click "Scan Email"
4. See if it's safe or dangerous

### Checking a Website
1. Click "Scan URL" on the dashboard
2. Enter the website address
3. Click "Scan URL"
4. Get instant security results

### Viewing Reports
1. Go to the "Reports" section
2. See all your previous scans
3. Download detailed PDF reports

## 🔐 Setting Up Security (Optional)

While PhishGuardAI works without extra setup, you can make it even better:

### Adding API Keys (Makes it Smarter)
1. **WHOISXML** - Helps check how old websites are
   - Go to whoisapi.com
   - Sign up for free
   - Copy your API key

2. **Google Safe Browsing** - Checks if websites are known threats
   - Go to Google Cloud Console
   - Enable Safe Browsing API
   - Get your API key

3. **AbuseIPDB** - Checks if IP addresses are reported
   - Go to abuseipdb.com
   - Sign up for free
   - Get your API key

Create a file called `.env` with:
```
WHOISXMLAPI_KEY=your_key_here
GOOGLE_SAFE_BROWSING_KEY=your_key_here
ABUSEIPDB_KEY=your_key_here
```

## 🧠 Understanding the Results

### What the Colors Mean:
- 🟢 **Green (Safe)**: This looks legitimate
- 🟡 **Yellow (Warning)**: Be careful, some suspicious elements
- 🔴 **Red (Danger)**: This is likely a phishing attempt

### Confidence Scores:
- **90-100%**: Very confident it's dangerous
- **70-89%**: Pretty sure it's dangerous
- **50-69%**: Could go either way
- **0-49%**: Probably safe

## 🛠️ Troubleshooting Common Issues

### "Command not found" errors
Make sure you're in the right folder:
```bash
# Check current folder
pwd  # Mac/Linux
cd   # Windows

# Navigate to project folder
cd path/to/phishguardai
```

### "Port already in use" error
The system is already running. Either:
1. Use the existing instance, or
2. Stop the current one:
```bash
# Find the process
netstat -ano | findstr :8000  # Windows
lsof -i :8000                 # Mac/Linux

# Kill the process (replace PID with actual number)
taskkill /PID [number] /F     # Windows
kill [number]                 # Mac/Linux
```

### "Connection refused" errors
Make sure both backend and frontend are running:
- Backend should show "Uvicorn running on http://0.0.0.0:8000"
- Frontend should show "ready - started server on 0.0.0.0:3000"

## 📚 Learning More

### Want to understand how it works?
Check out these files:
- `train.py` - How the AI learns to detect phishing
- `phishing_nlp_indicators.py` - How emails are analyzed
- `threat_intel_module.py` - How external security data is used

### Want to customize it?
- Modify `frontend_dashboard/app/page.js` to change the dashboard
- Edit `backend_sqlite.py` to add new features
- Update `pdf_report_generator.py` to change report format

### Need help?
- Check the main `README.md` for detailed technical information
- Look at the documentation files in the project
- Open an issue on GitHub if you find a bug

## 🎉 You're Ready!

Congratulations! You now know how to:
- Install and run PhishGuardAI
- Check emails and websites for threats
- Understand the security results
- Troubleshoot common problems

Remember: This tool helps protect you, but always use common sense online. If something feels wrong, trust your instincts!

---

**Need more help?** Check out our full documentation or reach out to the community!
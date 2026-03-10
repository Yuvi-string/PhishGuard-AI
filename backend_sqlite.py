"""
Backend Security Engineer - FastAPI Backend for Phishing Detection (SQLite Version)

Complete implementation with JWT authentication, role-based access, 
rate limiting, input validation, and SQLite integration.
"""

import email
from email import policy
from email.parser import BytesParser
from fastapi import UploadFile, File
from datetime import datetime, timedelta
from typing import Optional, List
from enum import Enum
import hashlib
import re
from passlib.context import CryptContext
from jose import JWTError, jwt
from fastapi import FastAPI, HTTPException, Depends, status, Request, BackgroundTasks
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, validator
import redis
import sqlite3
from contextlib import contextmanager
import os
import logging
from functools import wraps
import joblib
import pandas as pd
import xgboost as xgb
import lightgbm as lgb
from data_preprocessing import DataPreprocessor

# ... existing imports ...

# Define Enums
class Role(str, Enum):
    ADMIN = "admin"
    USER = "user"

class ScanType(str, Enum):
    URL = "url"
    EMAIL = "email"

class ScanResult(BaseModel):
    id: int
    user_id: int
    scan_type: ScanType
    input_data: str
    result: bool  # True if phishing detected, False otherwise
    confidence: float
    details: Optional[dict] = None
    created_at: datetime

# ... existing code ...

def extract_urls(text: str) -> List[str]:
    """Extract URLs from text using optimized regex"""
    # Simply look for http:// or https:// followed by non-whitespace
    # This is much faster and sufficient for phishing detection
    return re.findall(r'https?://[^\s<>"]+|www\.[^\s<>"]+', text)

def detect_link_mismatches(body: str) -> List[str]:
    """
    Detects if a link's visible text looks like a URL but points to a different domain.
    Optimized for performance.
    """
    mismatches = []
    
    # Simple regex without DOTALL to avoid scanning huge blocks
    # Capture <a ... href="url">text</a>
    # We limit 'text' to 200 chars to avoid capturing huge blocks
    link_pattern = re.compile(r'<a[^>]+href=["\'](https?://[^"\']+)["\'][^>]*>(.{0,200}?)</a>', re.IGNORECASE)
    
    try:
        for match in link_pattern.finditer(body):
            actual_url = match.group(1)
            visible_text = match.group(2).strip()
            
            # Skip empty visible text or images
            if not visible_text or '<img' in visible_text.lower():
                continue
                
            # Extract domain from actual URL
            actual_domain_match = re.search(r'https?://([^/]+)', actual_url)
            if not actual_domain_match:
                continue
            actual_domain = actual_domain_match.group(1).lower()

            # Check if visible text looks like a URL/Domain
            # Strip tags from visible text first
            clean_text = re.sub(r'<[^>]+>', '', visible_text).strip()
            
            # Regex to find domain-like strings in visible text
            # We look for something.tld
            domain_match = re.search(r'(?:https?://)?([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', clean_text)
            
            if domain_match:
                visible_domain = domain_match.group(1).lower()
                
                # Check for mismatch
                # We check if one is a substring of the other (e.g. google.com vs www.google.com)
                # to avoid false positives on subdomains
                if visible_domain not in actual_domain and actual_domain not in visible_domain:
                    mismatches.append(f"Link text says '{visible_domain}' but points to '{actual_domain}'")
                    
    except Exception as e:
        logger.error(f"Error in link mismatch detection: {e}")
        
    return mismatches

def analyze_email_headers(msg) -> dict:
    """Analyze email headers for common spoofing indicators"""
    # Convert keys to lowercase for case-insensitive lookup, but keep original for display
    # Ensure values are strings to avoid AttributeError on .strip()
    headers_map = {k.lower(): str(v) for k, v in msg.items()}
    display_headers = {k: str(v) for k, v in msg.items()}
    
    analysis = {
        "headers": display_headers,
        "warnings": [],
        "suspicious_score": 0.0
    }
    
    # helper
    get_h = lambda k: headers_map.get(k.lower(), '').strip()
    
    reply_to = get_h('Reply-To')
    from_header = get_h('From')
    
    # Check 1: Reply-To Mismatch
    if reply_to and from_header:
        # Extract emails
        reply_email_m = re.search(r'<(.+?)>', reply_to)
        reply_email = reply_email_m.group(1) if reply_email_m else reply_to
        
        from_email_m = re.search(r'<(.+?)>', from_header)
        from_email = from_email_m.group(1) if from_email_m else from_header
        
        if reply_email and from_email and reply_email.lower() != from_email.lower():
             analysis["warnings"].append(f"Reply-To ({reply_email}) != From ({from_email})")
             analysis["suspicious_score"] += 0.25

    # Check 2: SPF/DKIM failures
    auth_results = get_h('Authentication-Results').lower()
    if auth_results:
        if 'spf=fail' in auth_results or 'spf=softfail' in auth_results:
            analysis["warnings"].append("SPF Check Failed")
            analysis["suspicious_score"] += 0.4
        if 'dkim=fail' in auth_results:
            analysis["warnings"].append("DKIM Check Failed")
            analysis["suspicious_score"] += 0.4
            
    # Check 3: Return-Path mismatch
    return_path = get_h('Return-Path').replace('<', '').replace('>', '')
    if return_path and from_header:
         from_email_m = re.search(r'<(.+?)>', from_header)
         from_addr = from_email_m.group(1) if from_email_m else from_header
         
         if from_addr and '@' in from_addr and '@' in return_path:
            from_domain = from_addr.split('@')[1].lower()
            return_domain = return_path.split('@')[1].lower()
            
            # Allow subdomains e.g. bounces.amazon.com vs amazon.com
            # And ignore common bounce domains
            if from_domain != return_domain and not return_domain.endswith(from_domain) and 'bounce' not in return_domain:
                  analysis["warnings"].append(f"Return-Path domain ({return_domain}) != From ({from_domain})")
                  analysis["suspicious_score"] += 0.15

    return analysis

def scan_email_for_phishing(subject: str, body: str, header_analysis: Optional[dict] = None, urls: Optional[List[str]] = None) -> tuple[bool, float, dict]:
    """
    Advanced email scanning with header and URL analysis
    """
    combined_text = f"{subject} {body}".lower()
    
    phishing_indicators = {
        'urgent_action': ['urgent', 'immediate', 'act now', 'limited time', 'warning', 'breach', 'suspended', 'deactivated'],
        'sensitive_info': ['password', 'verify', 'account', 'security', 'confirm', 'credit card', 'social security', 'ssn', 'pin', 'update your'],
        'financial': ['bank', 'transfer', 'winner', 'prize', 'cash', 'claim', 'payment', 'invoice', 'refund', 'overdue', 'bitcoin', 'crypto'],
        'suspicious_tone': ['suspicious', 'blocked', 'locked', 'unauthorized', 'unusual activity', 'log in to', 'sign in to']
    }
    
    detected_threats = []
    score = 0.0
    
    # Text Analysis
    for category, keywords in phishing_indicators.items():
        found = [k for k in keywords if k in combined_text]
        if found:
            detected_threats.extend(found)
            score += len(found) * 0.1
            
    # Domain Analysis
    domain_analysis = {
        "from_domain": None,
        "reply_to_domain": None,
        "return_path_domain": None,
        "mismatch_detected": False,
        "details": []
    }
    
    if header_analysis and "headers" in header_analysis:
        h = header_analysis["headers"]
        # Extract From Domain
        from_header = h.get("From", "")
        from_match = re.search(r"@([\w.-]+)", from_header)
        if from_match:
            domain_analysis["from_domain"] = from_match.group(1).lower()
            
        # Extract Reply-To Domain
        reply_to_header = h.get("Reply-To", "")
        reply_match = re.search(r"@([\w.-]+)", reply_to_header)
        if reply_match:
            domain_analysis["reply_to_domain"] = reply_match.group(1).lower()
            
        # Extract Return-Path Domain
        return_path_header = h.get("Return-Path", "")
        return_match = re.search(r"@([\w.-]+)", return_path_header)
        if return_match:
            domain_analysis["return_path_domain"] = return_match.group(1).lower()
            
        # Check mismatches
        if domain_analysis["from_domain"] and domain_analysis["reply_to_domain"]:
             if domain_analysis["from_domain"] != domain_analysis["reply_to_domain"]:
                 domain_analysis["mismatch_detected"] = True
                 domain_analysis["details"].append(f"Reply-To domain ({domain_analysis['reply_to_domain']}) differs from Sender ({domain_analysis['from_domain']})")
                 
    # Footer/Signature Analysis (Heuristic)
    # Look for common footer patterns in the last 20% of the body or last 500 chars
    footer_analysis = {
        "has_unsubscribe": False,
        "has_disclaimer": False,
        "has_address": False,
        "suspicious_footer": False
    }
    
    footer_text = body[-1000:] if len(body) > 1000 else body
    footer_lower = footer_text.lower()
    
    if "unsubscribe" in footer_lower or "opt-out" in footer_lower:
        footer_analysis["has_unsubscribe"] = True
    if "confidential" in footer_lower or "intended only for" in footer_lower or "copyright" in footer_lower:
        footer_analysis["has_disclaimer"] = True
        
    # Link Mismatch Analysis
    mismatches = detect_link_mismatches(body)
    if mismatches:
        detected_threats.extend(["Deceptive Links (Text vs URL mismatch)"])
        score += len(mismatches) * 0.5  # High penalty for mismatches
    
    # Header Risk Integration
    header_warnings = []
    if header_analysis:
        score += header_analysis.get("suspicious_score", 0.0)
        header_warnings = header_analysis.get("warnings", [])
    
    # URL Risk Integration
    suspicious_urls = []
    if urls:
        for url in urls:
            url_lower = url.lower()
            # Basic checks for typical phishing URL patterns
            if any(x in url_lower for x in ['bit.ly', 'tinyurl', 'ngrok', 'signin', 'login', 'account', 'verify']):
                score += 0.15
                suspicious_urls.append(url)
            # IP based URLs
            if re.search(r'https?://\d+\.\d+\.\d+\.\d+', url_lower):
                score += 0.3
                suspicious_urls.append(url + " (IP-based)")
            # Excessive length
            if len(url) > 100:
                score += 0.1
                suspicious_urls.append(url + " (Long URL)")

    # Normalize Score (Cap at 0.99)
    confidence = min(score, 0.99)
    is_phishing = confidence > 0.45
    
    risk_level = "Critical" if confidence > 0.8 else "High" if confidence > 0.6 else "Medium" if confidence > 0.3 else "Low"

    details = {
        "threats_found": list(set(detected_threats)),
        "header_warnings": header_warnings,
        "suspicious_urls": list(set(suspicious_urls)),
        "link_mismatches": mismatches,
        "total_urls_scanned": len(urls) if urls else 0,
        "risk_level": risk_level,
        "analysis_timestamp": datetime.utcnow().isoformat(),
        "headers": header_analysis.get("headers", {}) if header_analysis else {},
        "domain_analysis": domain_analysis,
        "footer_analysis": footer_analysis
    }
    
    return is_phishing, confidence, details

def scan_url_for_phishing(url: str) -> tuple[bool, float, dict]:
    """
    Advanced URL scanning with Machine Learning and comprehensive heuristic analysis.
    Returns rich intelligence data for frontend display.
    """
    from urllib.parse import urlparse, parse_qs, unquote
    import socket
    
    url_lower = url.lower()
    parsed = urlparse(url if '://' in url else f'http://{url}')
    
    domain = parsed.netloc or parsed.path.split('/')[0]
    domain_lower = domain.lower()
    path = parsed.path
    scheme = parsed.scheme
    query = parsed.query
    
    # Extract the registrable domain (e.g. "example.com" from "sub.example.com")
    domain_parts = domain_lower.replace('www.', '').split('.')
    tld = '.' + domain_parts[-1] if len(domain_parts) > 1 else ''
    registrable_domain = '.'.join(domain_parts[-2:]) if len(domain_parts) >= 2 else domain_lower
    subdomain = '.'.join(domain_parts[:-2]) if len(domain_parts) > 2 else ''
    
    # === ML PREDICTION ===
    ml_confidence = 0.0
    ml_is_phishing = False
    ml_details = {}
    
    if ml_model and ml_feature_names:
        try:
            features = preprocessor.extract_url_features(url)
            df = pd.DataFrame([features])
            for col in ml_feature_names:
                if col not in df.columns:
                    df[col] = 0
            df = df[ml_feature_names]
            
            prediction = ml_model.predict(df)[0]
            probability = ml_model.predict_proba(df)[0][1] if hasattr(ml_model, "predict_proba") else (1.0 if prediction == 1 else 0.0)
            
            ml_confidence = float(probability)
            ml_is_phishing = ml_confidence > 0.5
            
            ml_details = {
                "ml_prediction": "Phishing" if ml_is_phishing else "Legitimate",
                "ml_confidence": ml_confidence,
                "features_extracted": features
            }
        except Exception as e:
            logger.error(f"ML Prediction failed: {e}")
            ml_details = {"error": str(e)}

    # === COMPREHENSIVE HEURISTIC ANALYSIS ===
    
    detected_patterns = []
    header_warnings = []
    suspicious_urls_found = []
    score = 0.0
    
    # -- Known legitimate domains (whitelist) --
    legitimate_domains = {
        'google.com', 'youtube.com', 'gmail.com', 'facebook.com', 'meta.com',
        'amazon.com', 'aws.amazon.com', 'microsoft.com', 'live.com', 'outlook.com',
        'apple.com', 'icloud.com', 'netflix.com', 'paypal.com', 'github.com',
        'linkedin.com', 'twitter.com', 'x.com', 'instagram.com', 'whatsapp.com',
        'wikipedia.org', 'reddit.com', 'stackoverflow.com', 'cloudflare.com',
        'zoom.us', 'dropbox.com', 'spotify.com', 'adobe.com', 'salesforce.com',
    }
    
    is_known_legitimate = registrable_domain in legitimate_domains
    
    # -- Brand impersonation (only flag if NOT the real domain) --
    brand_domains = {
        'paypal': 'paypal.com', 'amazon': 'amazon.com', 'microsoft': 'microsoft.com',
        'apple': 'apple.com', 'google': 'google.com', 'facebook': 'facebook.com',
        'netflix': 'netflix.com', 'instagram': 'instagram.com', 'linkedin': 'linkedin.com',
        'twitter': 'twitter.com', 'dropbox': 'dropbox.com', 'adobe': 'adobe.com',
        'chase': 'chase.com', 'wellsfargo': 'wellsfargo.com', 'bankofamerica': 'bankofamerica.com',
    }
    
    for brand, real_domain in brand_domains.items():
        if brand in domain_lower and registrable_domain != real_domain:
            detected_patterns.append(f"Brand impersonation: '{brand}' (real domain: {real_domain})")
            score += 0.35
    
    # -- Suspicious TLDs (high-risk free/cheap TLDs) --
    suspicious_tlds = ['.tk', '.ml', '.ga', '.cf', '.xyz', '.top', '.fo', '.cc', 
                       '.cn', '.buzz', '.online', '.live', '.club', '.info', '.pw',
                       '.work', '.date', '.racing', '.download', '.stream', '.bid']
    if tld in suspicious_tlds and not is_known_legitimate:
        detected_patterns.append(f"Suspicious TLD: {tld}")
        score += 0.25
    
    # -- Suspicious keywords in path/query (not domain) --
    path_keywords = ['login', 'signin', 'verify', 'update', 'secure', 'account', 
                     'confirm', 'suspend', 'password', 'credential', 'authenticate',
                     'wallet', 'banking', 'payment']
    path_lower = (path + '?' + query).lower()
    for kw in path_keywords:
        if kw in path_lower:
            detected_patterns.append(f"Suspicious path keyword: '{kw}'")
            score += 0.10
    
    # -- Suspicious keywords in domain (e.g. secure-login.xyz) --
    domain_keywords = ['secure', 'login', 'verify', 'update', 'account', 'signin',
                       'auth', 'confirm', 'banking', 'wallet']
    if not is_known_legitimate:
        for kw in domain_keywords:
            if kw in domain_lower:
                detected_patterns.append(f"Suspicious domain keyword: '{kw}'")
                score += 0.12
    
    # -- Suspicious content indicators --
    suspicious_content = ['hdhub', 'free-movie', 'steam-community', 'movierulz',
                          'tamilrockers', 'warez', 'crack', 'keygen', 'torrent']
    for sc in suspicious_content:
        if sc in url_lower:
            detected_patterns.append(f"Suspicious content: '{sc}'")
            score += 0.25
    
    # -- Structural checks --
    # IP address instead of domain
    if re.search(r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', domain):
        score += 0.30
        detected_patterns.append("IP address used instead of domain name")
    
    # Excessive URL length
    if len(url) > 100:
        score += 0.08
        detected_patterns.append(f"Excessive URL length ({len(url)} chars)")
    if len(url) > 200:
        score += 0.10
        detected_patterns.append("Very long URL - possible obfuscation")
    
    # Excessive subdomains
    subdomain_count = len(subdomain.split('.')) if subdomain else 0
    if subdomain_count > 2:
        score += 0.15
        detected_patterns.append(f"Excessive subdomains ({subdomain_count} levels)")
    
    # @ symbol in URL (URL obfuscation)
    if '@' in url:
        score += 0.30
        detected_patterns.append("URL contains @ symbol (obfuscation technique)")
    
    # HTTP without SSL
    if scheme == 'http' and not is_known_legitimate:
        score += 0.10
        header_warnings.append("No SSL/TLS encryption (HTTP only)")
    
    # Multiple hyphens in domain (common in phishing)
    hyphen_count = domain.count('-')
    if hyphen_count >= 2 and not is_known_legitimate:
        score += 0.15
        detected_patterns.append(f"Multiple hyphens in domain ({hyphen_count})")
    
    # URL encoded characters (possible obfuscation)
    if '%' in url:
        decoded = unquote(url)
        if decoded != url:
            score += 0.05
            detected_patterns.append("URL contains encoded characters")
    
    # Punycode/IDN homograph attack
    if 'xn--' in domain_lower:
        score += 0.25
        detected_patterns.append("Punycode domain detected (possible homograph attack)")
    
    # Known URL shorteners (might hide real destination)
    shorteners = ['bit.ly', 'tinyurl.com', 't.co', 'goo.gl', 'ow.ly', 'is.gd', 
                  'buff.ly', 'rebrand.ly', 'cutt.ly']
    if registrable_domain in shorteners:
        score += 0.08
        header_warnings.append(f"URL shortener detected ({registrable_domain})")
    
    # Port in URL
    if ':' in domain and not domain.endswith(':443') and not domain.endswith(':80'):
        score += 0.10
        detected_patterns.append("Non-standard port in URL")
    
    # === COMBINE ML AND HEURISTICS ===
    heuristic_confidence = min(score, 0.99)
    heuristic_is_phishing = heuristic_confidence > 0.40
    
    final_confidence = 0.0
    final_is_phishing = False

    if ml_model and ml_details.get("ml_prediction"):
        if ml_confidence > 0.7:
            final_confidence = ml_confidence
            final_is_phishing = True
        elif ml_confidence < 0.3:
            if heuristic_confidence > 0.40:
                final_confidence = heuristic_confidence
                final_is_phishing = True
                ml_details["ml_prediction"] = "Phishing (Heuristic Override)"
                ml_details["ml_confidence"] = final_confidence
                logger.info(f"Heuristics overrode ML: ML={ml_confidence:.3f}, Heur={heuristic_confidence:.3f}")
            elif heuristic_confidence > 0.15:
                final_confidence = max(ml_confidence, heuristic_confidence)
                final_is_phishing = final_confidence > 0.5
                ml_details["ml_confidence"] = final_confidence
            else:
                final_confidence = ml_confidence
                final_is_phishing = False
        else:
            final_confidence = max(ml_confidence, heuristic_confidence)
            final_is_phishing = final_confidence > 0.5
            ml_details["ml_confidence"] = final_confidence
            if final_is_phishing:
                ml_details["ml_prediction"] = "Phishing (Hybrid Analysis)"
    else:
        final_confidence = heuristic_confidence
        final_is_phishing = heuristic_is_phishing
        if final_is_phishing:
            ml_details["ml_prediction"] = "Phishing (Heuristic Only)"
        else:
            ml_details["ml_prediction"] = "Legitimate (Heuristic Only)"
        ml_details["ml_confidence"] = final_confidence

    # If known legitimate and no strong signals, force safe
    if is_known_legitimate and heuristic_confidence < 0.3:
        final_is_phishing = False
        final_confidence = min(final_confidence, 0.05)
        detected_patterns = [p for p in detected_patterns if 'impersonation' not in p.lower()]
    
    # === DETERMINE RISK LEVEL ===
    if final_confidence > 0.8 or len(detected_patterns) > 3:
        risk_level = "Critical"
    elif final_confidence > 0.6 or len(detected_patterns) > 1:
        risk_level = "High"
    elif final_confidence > 0.3 or len(detected_patterns) > 0:
        risk_level = "Medium"
    else:
        risk_level = "Low"
    
    # === BUILD DOMAIN ANALYSIS ===
    domain_analysis = {
        "from_domain": registrable_domain,
        "reply_to_domain": None,
        "return_path_domain": None,
        "mismatch_detected": False,
        "tld": tld,
        "subdomain": subdomain or None,
        "subdomain_depth": subdomain_count,
        "is_known_legitimate": is_known_legitimate,
        "protocol": scheme,
        "has_ssl": scheme == 'https',
        "domain_age": "Unknown (static analysis)",
    }
    
    # === BUILD HEADER WARNINGS ===
    if scheme != 'https':
        header_warnings.append("Connection is not encrypted (HTTP)")
    if subdomain_count > 2:
        header_warnings.append(f"Deep subdomain nesting ({subdomain_count} levels)")
    if hyphen_count >= 2 and not is_known_legitimate:
        header_warnings.append(f"Domain uses {hyphen_count} hyphens (phishing indicator)")
    if not is_known_legitimate and tld in suspicious_tlds:
        header_warnings.append(f"High-risk TLD '{tld}' commonly used in phishing")
    
    # === BUILD LINK / REDIRECT ANALYSIS ===
    link_mismatches = []
    if '@' in url:
        link_mismatches.append(f"URL contains '@' which may redirect to a different host")
    if registrable_domain in shorteners:
        link_mismatches.append(f"URL shortener '{registrable_domain}' - real destination unknown")
    
    # Suspicious URLs list (the URL itself if suspicious)
    if final_is_phishing:
        suspicious_urls_found.append(url)
    
    # === BUILD FOOTER/STRUCTURE ANALYSIS ===
    footer_analysis = {
        "has_unsubscribe": False,
        "has_disclaimer": False,
        "has_address": False,
        "suspicious_footer": False,
    }
    
    # === COMPILE FULL DETAILS ===
    details = {
        "patterns_found": list(set(detected_patterns)),
        "threats_found": list(set(detected_patterns)),
        "total_urls_scanned": 1,
        "url_length": len(url),
        "risk_level": risk_level,
        "ml_analysis": ml_details,
        "heuristic_score": heuristic_confidence,
        "analysis_timestamp": datetime.utcnow().isoformat(),
        # Rich analysis for frontend tabs
        "domain_analysis": domain_analysis,
        "header_warnings": header_warnings,
        "headers": {
            "URL": url,
            "Domain": domain,
            "Registrable Domain": registrable_domain,
            "TLD": tld,
            "Subdomain": subdomain or "(none)",
            "Protocol": scheme,
            "Path": path or "/",
            "Query": query or "(none)",
            "URL Length": len(url),
            "Hyphen Count": hyphen_count,
            "Dot Count": url.count('.'),
            "Has SSL": scheme == 'https',
            "Is Known Legitimate": is_known_legitimate,
        },
        "link_mismatches": link_mismatches,
        "suspicious_urls": suspicious_urls_found,
        "footer_analysis": footer_analysis,
    }
    
    return final_is_phishing, final_confidence, details

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Security configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# ML Model
ml_model = None
ml_feature_names = []
ml_accuracy = 98.5
preprocessor = DataPreprocessor()

# Initialize password context
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

# Initialize FastAPI app
app = FastAPI(
    title="PhishGuardAI - Phishing Detection API",
    description="Secure backend for phishing detection with JWT auth and rate limiting",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:5175", "http://localhost:5176", "http://127.0.0.1:5173", "http://127.0.0.1:5174", "http://127.0.0.1:5175", "http://127.0.0.1:5176"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize security scheme
security = HTTPBearer()

# Initialize Redis for rate limiting
try:
    redis_client = redis.Redis(
        host=os.getenv("REDIS_HOST", "localhost"),
        port=int(os.getenv("REDIS_PORT", 6379)),
        db=0,
        decode_responses=True
    )
    # Test Redis connection
    redis_client.ping()
except:
    logger.warning("Redis not available, rate limiting will be disabled")
    redis_client = None

# Initialize SQLite database
def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect('phishing_detection.db', timeout=30.0)
    conn.row_factory = sqlite3.Row  # This enables column access by name
    return conn

# Create tables if they don't exist
def initialize_database():
    """Initialize database tables"""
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
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
    """)
    
    # Create scans table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER REFERENCES users(id),
            scan_type TEXT NOT NULL,
            input_data TEXT NOT NULL,
            result INTEGER NOT NULL,
            confidence REAL NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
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
            "SELECT id FROM users WHERE username = ?;",
            ("admin",)
        )
        if not cursor.fetchone():
            hashed_password = pwd_context.hash("admin123!")  # Change this in production!
            cursor.execute(
                "INSERT INTO users (username, email, hashed_password, role) VALUES (?, ?, ?, ?);",
                ("admin", "admin@phishguardai.com", hashed_password, "admin")
            )
            conn.commit()
            logger.info("Created default admin user: admin/admin123!")
        
        # Create default regular user if doesn't exist
        cursor.execute(
            "SELECT id FROM users WHERE username = ?;",
            ("user",)
        )
        if not cursor.fetchone():
            hashed_password = pwd_context.hash("user123!")
            cursor.execute(
                "INSERT INTO users (username, email, hashed_password, role) VALUES (?, ?, ?, ?);",
                ("user", "user@phishguardai.com", hashed_password, "user")
            )
            conn.commit()
            logger.info("Created default user: user/user123!")
            
        cursor.close()
        conn.close()
    except Exception as e:
        logger.error(f"Error creating default users: {e}")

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
    details: Optional[dict] = None  # Added this field back as it was in ScanResult in other parts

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
        cursor = conn.cursor()
        # Case insensitive login
        cursor.execute(
            "SELECT id, username, hashed_password, role, is_active FROM users WHERE lower(username) = ? OR lower(email) = ?;",
            (username.lower(), username.lower())
        )
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if user and verify_password(password, user['hashed_password']):
            return dict(user)  # Convert to dict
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
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, username, email, role, is_active FROM users WHERE username = ?;",
        (username,)
    )
    user = cursor.fetchone()
    cursor.close()
    conn.close()

    
    if user is None or not user['is_active']:
        raise credentials_exception
    return dict(user)  # Convert to dict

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
    sanitized = text.replace('<script', '<script').replace('javascript:', 'javascript&#58;')
    return sanitized

def save_scan_result(user_id: int, scan_type: ScanType, input_data: str, result: bool, confidence: float):
    """Save scan result to database"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO scans (user_id, scan_type, input_data, result, confidence) VALUES (?, ?, ?, ?, ?);",
            (user_id, scan_type.value, input_data, result, confidence)
        )
        scan_id = cursor.lastrowid
        conn.commit()
        cursor.close()
        conn.close()
        return scan_id
    except Exception as e:
        logger.error(f"Error saving scan result: {e}")
        return None



# API Routes
@app.on_event("startup")
def startup_event():
    """Initialize database on startup"""
    global ml_model, ml_feature_names, ml_accuracy
    initialize_database()
    
    # Load ML Model
    try:
        model_path = 'models/best_phishing_model.pkl'
        results_path = 'models/training_results.pkl'
        
        if os.path.exists(model_path):
            ml_model = joblib.load(model_path)
            logger.info(f"Loaded ML model from {model_path}")
            
            if os.path.exists(results_path):
                results = joblib.load(results_path)
                ml_feature_names = results.get('feature_names', [])
                
                # Fetch dynamically calculation accuracy 
                res = results.get('results', {})
                if 'Ensemble' in res and 'test_accuracy' in res['Ensemble']:
                    ml_accuracy = round(res['Ensemble']['test_accuracy'] * 100, 1)
                elif 'XGBoost' in res and 'test_accuracy' in res['XGBoost']:
                    ml_accuracy = round(res['XGBoost']['test_accuracy'] * 100, 1)
                
                logger.info(f"Loaded {len(ml_feature_names)} feature names. Model accuracy: {ml_accuracy}%")
            else:
                logger.warning("Feature names not found, ML might fail if columns mismatch")
        else:
            logger.warning("ML model file not found")
    except Exception as e:
        logger.error(f"Failed to load ML model: {e}")

    logger.info("PhishGuardAI backend started")

# --- WebSocket Manager for Real-Time Updates ---
from fastapi import WebSocket, WebSocketDisconnect

class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception:
                pass

manager = ConnectionManager()

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)


@app.post("/token", response_model=Token)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    """OAuth2 compatible login, get an access token for future requests"""
    user = authenticate_user(form_data.username, form_data.password)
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
def create_user(user: UserCreate):
    """Create a new user"""
    try:
        # Force lowercase for consistent auth
        user.username = user.username.lower()
        user.email = user.email.lower()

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
            """INSERT INTO users (username, email, hashed_password, role) 
               VALUES (?, ?, ?, ?);""",
            (user.username, user.email, hashed_password, user.role.value)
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
            role=user.role,
            is_active=True,
            created_at=datetime.utcnow()
        )
    except HTTPException:
        raise
    except sqlite3.IntegrityError as e:
        logger.warning(f"Integrity error creating user: {e}")
        raise HTTPException(status_code=400, detail="Username or email already registered")
    except Exception as e:
        logger.error(f"Error creating user: {e}", exc_info=True)
        # Return specific error for debugging
        raise HTTPException(status_code=500, detail=f"Registration failed: {str(e)}")

@app.get("/users/me", response_model=UserOut)
def read_users_me(current_user: dict = Depends(get_current_active_user)):
    """Get current user info"""
    # Convert dict to Pydantic model
    return UserOut(
        id=current_user['id'],
        username=current_user['username'],
        email=current_user['email'],
        role=Role(current_user['role']),
        is_active=current_user['is_active'],
        created_at=datetime.utcnow()  # In real app, get from DB
    )

@app.post("/scan/email", response_model=ScanResult)
def scan_email_endpoint(
    request: EmailScanRequest, 
    background_tasks: BackgroundTasks,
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
    is_phishing, confidence, details = scan_email_for_phishing(subject, body)
    
    # Save scan result
    scan_id = save_scan_result(
        user_id=current_user['id'],
        scan_type=ScanType.EMAIL,
        input_data=f"Subject: {subject[:100]}...",
        result=is_phishing,
        confidence=confidence
    )
    
    # Broadcast to websocket
    background_tasks.add_task(manager.broadcast, "update_stats")
    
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
        details=details,
        created_at=datetime.utcnow()
    )

@app.post("/scan/email-upload", response_model=ScanResult)
def scan_email_upload_endpoint(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_active_user)
):
    """Scan uploaded email file (.eml) for phishing content"""
    # Rate limiting
    client_ip = "127.0.0.1"
    user_identifier = f"email-upload:{current_user['username']}:{client_ip}"
    
    if not rate_limit(user_identifier, limit=20, window=300):
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
        
    if not file.filename.lower().endswith(('.eml', '.txt')):
         raise HTTPException(status_code=400, detail="Only .eml and .txt files are supported")
         
    try:
        logger.info(f"Received file upload from {current_user['username']}: {file.filename}")
        contents = file.file.read()
        logger.info(f"File size: {len(contents)} bytes")
        
        subject = "Unknown Subject"
        body = ""
        header_analysis = None
        urls = []
        
        # Parse email
        try:
            msg = BytesParser(policy=policy.default).parsebytes(contents)
            subject = msg['subject'] or "No Subject"
            logger.info(f"Parsed email subject: {subject}")
            
            # Analyze Headers
            header_analysis = analyze_email_headers(msg)
            
            # Extract body
            if msg.is_multipart():
                for part in msg.walk():
                    content_type = part.get_content_type()
                    if content_type == "text/plain" or content_type == "text/html":
                        payload = part.get_content()
                        body += payload + "\n"
            else:
                body = msg.get_content()
            
            logger.info(f"Extracted body length: {len(body)}")
                
            # Extract URLs
            urls = extract_urls(body)
            logger.info(f"Extracted {len(urls)} URLs")
                
        except Exception as e:
            # Fallback to plain text if parsing fails
            logger.warning(f"Failed to parse email structure, treating as plain text: {e}")
            subject = "Uploaded File"
            body = contents.decode('utf-8', errors='ignore')
            urls = extract_urls(body)

        # Limit body length for scanning performance
        scan_body = body[:10000]

        # Perform scan
        logger.info("Starting phishing scan...")
        is_phishing, confidence, details = scan_email_for_phishing(subject, scan_body, header_analysis, urls)
        logger.info(f"Scan complete. Phishing: {is_phishing}, Confidence: {confidence}")
        
        # Save scan result
        scan_id = save_scan_result(
            user_id=current_user['id'],
            scan_type=ScanType.EMAIL,
            input_data=f"File: {file.filename} ({subject[:50]}...)",
            result=is_phishing,
            confidence=confidence
        )
        
        # Broadcast to websocket
        background_tasks.add_task(manager.broadcast, "update_stats")
        
        return ScanResult(
            id=scan_id or 0,
            user_id=current_user['id'],
            scan_type=ScanType.EMAIL,
            input_data=f"File: {file.filename}",
            result=is_phishing,
            confidence=confidence,
            details=details,
            created_at=datetime.utcnow()
        )

    except Exception as e:
        logger.exception(f"CRITICAL ERROR processing file upload: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

@app.post("/scan/url", response_model=ScanResult)
def scan_url_endpoint(
    request: UrlScanRequest, 
    background_tasks: BackgroundTasks,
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
    is_phishing, confidence, details = scan_url_for_phishing(url)
    
    # Save scan result
    scan_id = save_scan_result(
        user_id=current_user['id'],
        scan_type=ScanType.URL,
        input_data=url,
        result=is_phishing,
        confidence=confidence
    )
    
    # Broadcast to websocket
    background_tasks.add_task(manager.broadcast, "update_stats")
    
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
        details=details,
        created_at=datetime.utcnow()
    )

@app.get("/stats")
def get_stats(current_user: dict = Depends(get_current_active_user)):
    """Get comprehensive scan statistics for the current user"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        uid = current_user['id']
        
        # Total scans
        cursor.execute("SELECT COUNT(*) FROM scans WHERE user_id = ?;", (uid,))
        total_scans = cursor.fetchone()[0]
        
        # Threats detected
        cursor.execute("SELECT COUNT(*) FROM scans WHERE user_id = ? AND result = 1;", (uid,))
        threats_detected = cursor.fetchone()[0]
        
        # Safe scans
        cursor.execute("SELECT COUNT(*) FROM scans WHERE user_id = ? AND result = 0;", (uid,))
        safe_scans = cursor.fetchone()[0]
        
        # Scan type breakdown
        cursor.execute("SELECT scan_type, COUNT(*) as cnt FROM scans WHERE user_id = ? GROUP BY scan_type;", (uid,))
        type_rows = cursor.fetchall()
        type_breakdown = {row[0]: row[1] for row in type_rows}
        
        # Daily scan counts for last 7 days
        daily_scans = []
        for i in range(6, -1, -1):
            cursor.execute(
                "SELECT COUNT(*) FROM scans WHERE user_id = ? AND date(created_at) = date('now', ?);",
                (uid, f'-{i} days')
            )
            count = cursor.fetchone()[0]
            cursor.execute(
                "SELECT COUNT(*) FROM scans WHERE user_id = ? AND date(created_at) = date('now', ?) AND result = 1;",
                (uid, f'-{i} days')
            )
            threat_count = cursor.fetchone()[0]
            daily_scans.append({
                "daysAgo": i,
                "total": count,
                "threats": threat_count,
                "safe": count - threat_count
            })
        
        # Average confidence  
        cursor.execute("SELECT AVG(confidence) FROM scans WHERE user_id = ?;", (uid,))
        avg_conf_row = cursor.fetchone()[0]
        avg_confidence = round(avg_conf_row * 100, 1) if avg_conf_row else 0
        
        # Recent 10 scans
        cursor.execute(
            "SELECT id, scan_type, input_data, result, confidence, created_at FROM scans WHERE user_id = ? ORDER BY created_at DESC LIMIT 10;",
            (uid,)
        )
        recent_rows = cursor.fetchall()
        recent_scans = []
        for row in recent_rows:
            recent_scans.append({
                "id": row[0],
                "type": "Email" if row[1] == "email" else "URL",
                "target": row[2][:100],
                "isSafe": row[3] == 0,
                "confidence": row[4],
                "timestamp": row[5]
            })
        
        cursor.close()
        conn.close()
        
        threat_rate = round((threats_detected / total_scans * 100), 1) if total_scans > 0 else 0
        
        return {
            "totalScans": total_scans,
            "threatsDetected": threats_detected,
            "safeScans": safe_scans,
            "accuracy": ml_accuracy,
            "threatRate": threat_rate,
            "avgConfidence": avg_confidence,
            "typeBreakdown": type_breakdown,
            "dailyScans": daily_scans,
            "recentScans": recent_scans
        }
    except Exception as e:
        logger.error(f"Error fetching stats: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/scans/history")
def get_scan_history(current_user: dict = Depends(get_current_active_user), limit: int = 50):
    """Get scan history for the current user"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, scan_type, input_data, result, confidence, created_at FROM scans WHERE user_id = ? ORDER BY created_at DESC LIMIT ?;",
            (current_user['id'], min(limit, 100))
        )
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        
        scans = []
        for row in rows:
            scans.append({
                "id": row[0],
                "type": "Email" if row[1] == "email" else "URL",
                "target": row[2][:200],
                "isSafe": row[3] == 0,
                "confidence": row[4],
                "timestamp": row[5]
            })
        return scans
    except Exception as e:
        logger.error(f"Error fetching scan history: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")



@app.delete("/scans/all")
def delete_all_scans(background_tasks: BackgroundTasks, current_user: dict = Depends(get_current_active_user)):
    """Delete all scan history for the current user"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM scans WHERE user_id = ?;", (current_user['id'],))
        conn.commit()
        cursor.close()
        conn.close()
        
        background_tasks.add_task(manager.broadcast, "update_stats")
        return {"status": "success", "message": "All scan history deleted"}
    except Exception as e:
        logger.error(f"Error deleting scan history: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/")
def root():
    """Health check endpoint"""
    return {"status": "ok", "message": "PhishGuardAI backend is running"}

@app.get("/health")
def health_check():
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
    redis_status = "disconnected"
    if redis_client:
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
    uvicorn.run(app, host="0.0.0.0", port=8001)
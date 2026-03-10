"""
Threat Intelligence Engineer - Threat Intelligence Module

Integrates:
- WHOISXML API for domain age
- Google Safe Browsing API
- AbuseIPDB
With proper security, fail-safe handling, and real-time checks.
"""

import os
import requests
import asyncio
import aiohttp
import time
import hashlib
import hmac
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging
from urllib.parse import urlparse
import socket
import ssl
from concurrent.futures import ThreadPoolExecutor
import threading
import queue

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ThreatIntelResult:
    """Data class for threat intelligence results"""
    domain: str
    ip_address: Optional[str] = None
    domain_age_days: Optional[int] = None
    is_safe_browsing_threat: bool = False
    safe_browsing_threat_types: List[str] = None
    abuseipdb_score: Optional[float] = None
    abuseipdb_reports: Optional[int] = None
    abuseipdb_categories: List[str] = None
    risk_level: str = "low"  # low, medium, high, critical
    last_checked: datetime = None
    error_messages: List[str] = None

class ThreatIntelCache:
    """Simple in-memory cache for threat intelligence results"""
    
    def __init__(self, ttl_minutes: int = 15):
        self.cache = {}
        self.ttl_minutes = ttl_minutes
        self.lock = threading.Lock()
    
    def get(self, key: str) -> Optional[ThreatIntelResult]:
        """Get cached result if not expired"""
        with self.lock:
            if key in self.cache:
                result, timestamp = self.cache[key]
                if datetime.now() - timestamp < timedelta(minutes=self.ttl_minutes):
                    return result
                else:
                    del self.cache[key]
            return None
    
    def set(self, key: str, value: ThreatIntelResult):
        """Set cached result with timestamp"""
        with self.lock:
            self.cache[key] = (value, datetime.now())
    
    def invalidate(self, key: str):
        """Remove item from cache"""
        with self.lock:
            if key in self.cache:
                del self.cache[key]

class ThreatIntelModule:
    """Main threat intelligence module"""
    
    def __init__(self):
        # Load API keys from environment variables
        self.whoisxmlapi_key = os.getenv("WHOISXMLAPI_KEY")
        self.google_safe_browsing_key = os.getenv("GOOGLE_SAFE_BROWSING_KEY")
        self.abuseipdb_key = os.getenv("ABUSEIPDB_KEY")
        
        # Initialize cache
        self.cache = ThreatIntelCache(ttl_minutes=15)
        
        # Session for connection pooling
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'PhishGuardAI-ThreatIntel/1.0'
        })
        
        # Thread pool for parallel requests
        self.executor = ThreadPoolExecutor(max_workers=5)
        
        # Validate API keys availability
        self.api_keys_available = {
            'whoisxmlapi': bool(self.whoisxmlapi_key),
            'google_safe_browsing': bool(self.google_safe_browsing_key),
            'abuseipdb': bool(self.abuseipdb_key)
        }
        
        logger.info(f"API Keys available: {self.api_keys_available}")
    
    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL"""
        try:
            parsed = urlparse(url)
            domain = parsed.netloc
            if ':' in domain:  # Remove port if present
                domain = domain.split(':')[0]
            return domain.lower()
        except Exception as e:
            logger.error(f"Error extracting domain from URL {url}: {e}")
            return url.lower()
    
    def _get_ip_from_domain(self, domain: str) -> Optional[str]:
        """Get IP address from domain"""
        try:
            return socket.gethostbyname(domain)
        except Exception as e:
            logger.error(f"Error resolving IP for domain {domain}: {e}")
            return None
    
    def _calculate_risk_level(self, result: ThreatIntelResult) -> str:
        """Calculate overall risk level based on threat indicators"""
        risk_score = 0
        
        # Domain age factor (new domains are suspicious)
        if result.domain_age_days is not None:
            if result.domain_age_days < 30:  # Less than 30 days
                risk_score += 2
            elif result.domain_age_days < 90:  # Less than 90 days
                risk_score += 1
        
        # Safe browsing threat
        if result.is_safe_browsing_threat:
            risk_score += 3
        
        # AbuseIPDB score
        if result.abuseipdb_score is not None:
            if result.abuseipdb_score >= 75:
                risk_score += 3
            elif result.abuseipdb_score >= 50:
                risk_score += 2
            elif result.abuseipdb_score >= 25:
                risk_score += 1
        
        # Determine risk level
        if risk_score >= 5:
            return "critical"
        elif risk_score >= 3:
            return "high"
        elif risk_score >= 1:
            return "medium"
        else:
            return "low"
    
    def _validate_response(self, response: requests.Response) -> bool:
        """Validate API response"""
        return response is not None and response.status_code == 200
    
    def _make_secure_request(self, url: str, headers: Dict = None, params: Dict = None, timeout: int = 10) -> Optional[requests.Response]:
        """Make a secure HTTP request with error handling"""
        try:
            response = self.session.get(
                url, 
                headers=headers, 
                params=params, 
                timeout=timeout
            )
            return response
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed for {url}: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error for {url}: {e}")
            return None
    
    def _check_whoisxmlapi(self, domain: str) -> Dict:
        """Check domain age using WHOISXML API"""
        if not self.api_keys_available['whoisxmlapi']:
            logger.warning("WHOISXMLAPI key not available, skipping domain age check")
            return {"domain_age_days": None, "error": "WHOISXMLAPI key not configured"}
        
        try:
            url = "https://www.whoisxmlapi.com/whoisserver/WhoisService"
            params = {
                "apiKey": self.whoisxmlapi_key,
                "domainName": domain,
                "outputFormat": "JSON"
            }
            
            response = self._make_secure_request(url, params=params)
            
            if not self._validate_response(response):
                error_msg = f"WHOISXMLAPI request failed with status {response.status_code if response else 'None'}"
                logger.error(error_msg)
                return {"domain_age_days": None, "error": error_msg}
            
            data = response.json()
            
            # Extract creation date if available
            if "WhoisRecord" in data and "createdDate" in data["WhoisRecord"]:
                created_date_str = data["WhoisRecord"]["createdDate"]
                try:
                    # Parse creation date
                    created_date = datetime.fromisoformat(created_date_str.replace('Z', '+00:00'))
                    today = datetime.now()
                    age_days = (today - created_date).days
                    return {"domain_age_days": max(age_days, 0)}  # Ensure non-negative
                except Exception as e:
                    logger.error(f"Error parsing creation date for {domain}: {e}")
                    return {"domain_age_days": None, "error": f"Date parsing error: {e}"}
            else:
                logger.warning(f"No creation date found for {domain} in WHOIS data")
                return {"domain_age_days": None, "error": "Creation date not available in response"}
                
        except Exception as e:
            error_msg = f"Error querying WHOISXMLAPI for {domain}: {e}"
            logger.error(error_msg)
            return {"domain_age_days": None, "error": error_msg}
    
    def _check_google_safe_browsing(self, url: str) -> Dict:
        """Check URL against Google Safe Browsing API"""
        if not self.api_keys_available['google_safe_browsing']:
            logger.warning("Google Safe Browsing key not available, skipping threat check")
            return {"is_threat": False, "threat_types": [], "error": "Google Safe Browsing key not configured"}
        
        try:
            url = "https://safebrowsing.googleapis.com/v4/threatMatches:find"
            params = {
                "key": self.google_safe_browsing_key
            }
            
            payload = {
                "client": {
                    "clientId": "phishguardai",
                    "clientVersion": "1.0"
                },
                "threatInfo": {
                    "threatTypes": [
                        "MALWARE",
                        "SOCIAL_ENGINEERING",
                        "UNWANTED_SOFTWARE",
                        "POTENTIALLY_HARMFUL_APPLICATION"
                    ],
                    "platformTypes": ["ANY_PLATFORM"],
                    "threatEntryTypes": ["URL"],
                    "threatEntries": [
                        {"url": url}
                    ]
                }
            }
            
            headers = {
                "Content-Type": "application/json"
            }
            
            response = self._make_secure_request(
                url, 
                headers=headers, 
                params=params, 
                timeout=15  # Longer timeout for Safe Browsing
            )
            
            if not self._validate_response(response):
                error_msg = f"Google Safe Browsing request failed with status {response.status_code if response else 'None'}"
                logger.error(error_msg)
                return {"is_threat": False, "threat_types": [], "error": error_msg}
            
            data = response.json()
            
            if "matches" in data and len(data["matches"]) > 0:
                threat_types = [match["threatType"] for match in data["matches"]]
                return {"is_threat": True, "threat_types": threat_types}
            else:
                return {"is_threat": False, "threat_types": []}
                
        except Exception as e:
            error_msg = f"Error querying Google Safe Browsing for {url}: {e}"
            logger.error(error_msg)
            return {"is_threat": False, "threat_types": [], "error": error_msg}
    
    def _check_abuseipdb(self, ip_address: str) -> Dict:
        """Check IP address against AbuseIPDB"""
        if not self.api_keys_available['abuseipdb']:
            logger.warning("AbuseIPDB key not available, skipping IP reputation check")
            return {"score": None, "reports": None, "categories": [], "error": "AbuseIPDB key not configured"}
        
        try:
            url = "https://api.abuseipdb.com/api/v2/check"
            params = {
                "ipAddress": ip_address,
                "maxAgeInDays": 90,
                "verbose": ""
            }
            
            headers = {
                "Key": self.abuseipdb_key,
                "Accept": "application/json"
            }
            
            response = self._make_secure_request(url, headers=headers, params=params)
            
            if not self._validate_response(response):
                error_msg = f"AbuseIPDB request failed with status {response.status_code if response else 'None'}"
                logger.error(error_msg)
                return {"score": None, "reports": None, "categories": [], "error": error_msg}
            
            data = response.json()
            
            if "data" in data:
                abuse_data = data["data"]
                return {
                    "score": abuse_data.get("abuseConfidenceScore"),
                    "reports": abuse_data.get("numReports"),
                    "categories": abuse_data.get("usageType", ""),  # This might need adjustment based on actual response
                    "isp": abuse_data.get("isp", ""),
                    "country": abuse_data.get("countryName", "")
                }
            else:
                logger.warning(f"No data found for {ip_address} in AbuseIPDB response")
                return {"score": None, "reports": None, "categories": [], "error": "No data in response"}
                
        except Exception as e:
            error_msg = f"Error querying AbuseIPDB for {ip_address}: {e}"
            logger.error(error_msg)
            return {"score": None, "reports": None, "categories": [], "error": error_msg}
    
    def check_single_indicator(self, indicator: str, indicator_type: str = "url") -> ThreatIntelResult:
        """Check a single indicator (domain, URL, or IP)"""
        start_time = time.time()
        
        # Normalize indicator
        indicator = indicator.strip().lower()
        
        # Create cache key
        cache_key = f"{indicator}:{indicator_type}:{hashlib.md5(indicator.encode()).hexdigest()[:8]}"
        
        # Check cache first
        cached_result = self.cache.get(cache_key)
        if cached_result:
            logger.info(f"Returning cached result for {indicator}")
            return cached_result
        
        # Initialize result object
        result = ThreatIntelResult(
            domain="",
            ip_address=None,
            domain_age_days=None,
            is_safe_browsing_threat=False,
            safe_browsing_threat_types=[],
            abuseipdb_score=None,
            abuseipdb_reports=None,
            abuseipdb_categories=[],
            risk_level="low",
            last_checked=datetime.now(),
            error_messages=[]
        )
        
        try:
            # Determine what we're checking
            if indicator_type == "ip":
                ip_address = indicator
                domain = ""
            else:
                # Assume it's a domain or URL
                if indicator.startswith(('http://', 'https://')):
                    domain = self._extract_domain(indicator)
                    result.domain = domain
                    ip_address = self._get_ip_from_domain(domain)
                else:
                    domain = indicator
                    result.domain = domain
                    ip_address = self._get_ip_from_domain(domain)
            
            result.ip_address = ip_address
            
            # Check WHOISXMLAPI for domain age (if it's a domain)
            if domain and domain != "":
                whois_result = self._check_whoisxmlapi(domain)
                if "domain_age_days" in whois_result:
                    result.domain_age_days = whois_result["domain_age_days"]
                if "error" in whois_result:
                    result.error_messages.append(f"WHOIS: {whois_result['error']}")
            
            # Check Google Safe Browsing (if it's a URL)
            if indicator_type == "url":
                safe_browsing_result = self._check_google_safe_browsing(indicator)
                result.is_safe_browsing_threat = safe_browsing_result["is_threat"]
                result.safe_browsing_threat_types = safe_browsing_result["threat_types"]
                if "error" in safe_browsing_result:
                    result.error_messages.append(f"Safe Browsing: {safe_browsing_result['error']}")
            
            # Check AbuseIPDB (if we have an IP)
            if ip_address:
                abuseipdb_result = self._check_abuseipdb(ip_address)
                result.abuseipdb_score = abuseipdb_result.get("score")
                result.abuseipdb_reports = abuseipdb_result.get("reports")
                # Add ISP and country info to categories
                isp = abuseipdb_result.get("isp", "")
                country = abuseipdb_result.get("country", "")
                if isp:
                    result.abuseipdb_categories.append(f"ISP: {isp}")
                if country:
                    result.abuseipdb_categories.append(f"Country: {country}")
                
                if "error" in abuseipdb_result:
                    result.error_messages.append(f"AbuseIPDB: {abuseipdb_result['error']}")
            
            # Calculate risk level
            result.risk_level = self._calculate_risk_level(result)
            
            # Cache the result
            self.cache.set(cache_key, result)
            
            elapsed_time = time.time() - start_time
            logger.info(f"Threat intel check completed for {indicator} in {elapsed_time:.2f}s, risk: {result.risk_level}")
            
            return result
            
        except Exception as e:
            error_msg = f"Unexpected error during threat intel check for {indicator}: {e}"
            logger.error(error_msg)
            
            # Return partial result with error
            result.error_messages.append(error_msg)
            result.risk_level = "unknown"
            result.last_checked = datetime.now()
            
            # Cache even partial results
            self.cache.set(cache_key, result)
            
            return result
    
    def check_multiple_indicators(self, indicators: List[Tuple[str, str]]) -> List[ThreatIntelResult]:
        """Check multiple indicators concurrently"""
        results = []
        
        # Submit all tasks to thread pool
        futures = []
        for indicator, indicator_type in indicators:
            future = self.executor.submit(self.check_single_indicator, indicator, indicator_type)
            futures.append((future, indicator, indicator_type))
        
        # Collect results
        for future, indicator, indicator_type in futures:
            try:
                result = future.result(timeout=30)  # 30 second timeout per indicator
                results.append(result)
            except Exception as e:
                logger.error(f"Error checking {indicator} ({indicator_type}): {e}")
                # Create error result
                error_result = ThreatIntelResult(
                    domain=indicator if indicator_type != "ip" else "",
                    ip_address=indicator if indicator_type == "ip" else None,
                    risk_level="unknown",
                    last_checked=datetime.now(),
                    error_messages=[f"Processing error: {e}"]
                )
                results.append(error_result)
        
        return results
    
    def close(self):
        """Close resources"""
        self.executor.shutdown(wait=True)
        self.session.close()
        logger.info("Threat Intel Module closed")

# Convenience function for easy use
def get_threat_intel_result(indicator: str, indicator_type: str = "url") -> ThreatIntelResult:
    """Convenience function to get threat intelligence for a single indicator"""
    module = ThreatIntelModule()
    try:
        result = module.check_single_indicator(indicator, indicator_type)
        return result
    finally:
        module.close()

# Async wrapper for async environments
class AsyncThreatIntelModule:
    """Async wrapper for threat intelligence module"""
    
    def __init__(self):
        self.sync_module = ThreatIntelModule()
    
    async def check_single_indicator(self, indicator: str, indicator_type: str = "url") -> ThreatIntelResult:
        """Async version of check_single_indicator"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None, 
            self.sync_module.check_single_indicator, 
            indicator, 
            indicator_type
        )
    
    async def check_multiple_indicators(self, indicators: List[Tuple[str, str]]) -> List[ThreatIntelResult]:
        """Async version of check_multiple_indicators"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            self.sync_module.check_multiple_indicators,
            indicators
        )
    
    def close(self):
        """Close resources"""
        self.sync_module.close()

# Example usage
if __name__ == "__main__":
    # Example usage
    module = ThreatIntelModule()
    
    try:
        # Example 1: Check a URL
        print("Checking URL: https://example.com")
        result = module.check_single_indicator("https://example.com", "url")
        print(f"Risk Level: {result.risk_level}")
        print(f"Domain Age: {result.domain_age_days} days")
        print(f"Safe Browsing Threat: {result.is_safe_browsing_threat}")
        print(f"AbuseIPDB Score: {result.abuseipdb_score}")
        print(f"Errors: {result.error_messages}")
        print("-" * 50)
        
        # Example 2: Check a domain
        print("Checking domain: google.com")
        result = module.check_single_indicator("google.com", "domain")
        print(f"Risk Level: {result.risk_level}")
        print(f"Domain Age: {result.domain_age_days} days")
        print(f"AbuseIPDB Score: {result.abuseipdb_score}")
        print(f"Errors: {result.error_messages}")
        print("-" * 50)
        
        # Example 3: Check an IP address
        print("Checking IP: 8.8.8.8")
        result = module.check_single_indicator("8.8.8.8", "ip")
        print(f"Risk Level: {result.risk_level}")
        print(f"AbuseIPDB Score: {result.abuseipdb_score}")
        print(f"Errors: {result.error_messages}")
        print("-" * 50)
        
        # Example 4: Check multiple indicators
        print("Checking multiple indicators...")
        indicators = [
            ("https://google.com", "url"),
            ("8.8.8.8", "ip"),
            ("facebook.com", "domain")
        ]
        results = module.check_multiple_indicators(indicators)
        for i, result in enumerate(results):
            print(f"Indicator {i+1}: Risk Level: {result.risk_level}, Domain: {result.domain}, IP: {result.ip_address}")
        
    finally:
        module.close()
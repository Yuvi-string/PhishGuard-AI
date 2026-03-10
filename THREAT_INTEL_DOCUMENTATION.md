# PhishGuardAI Threat Intelligence Module

## Overview
A comprehensive threat intelligence module that integrates multiple threat feeds including WHOISXML API for domain age, Google Safe Browsing API for URL reputation, and AbuseIPDB for IP reputation. Features include API key security, fail-safe handling, and real-time checks.

## Features

### ✅ WHOISXML API Integration
- Domain age detection (creation date calculation)
- Secure API key handling
- Fail-safe when API key is not available
- Response validation and error handling

### ✅ Google Safe Browsing API Integration
- URL threat detection (malware, social engineering, unwanted software)
- Threat type categorization
- Secure API key handling
- Fail-safe when API key is not available

### ✅ AbuseIPDB Integration
- IP reputation scoring
- Report count tracking
- Threat category identification
- Secure API key handling
- Fail-safe when API key is not available

### ✅ Security Features
- API keys stored in environment variables
- Secure HTTP requests with timeouts
- Input validation and sanitization
- Thread-safe caching mechanism

### ✅ Fail-Safe Handling
- Graceful degradation when API keys are unavailable
- Error reporting without exposing sensitive information
- Fallback to reduced functionality mode
- Proper exception handling

### ✅ Performance Optimization
- In-memory caching with TTL (15 minutes)
- Concurrent request handling
- Connection pooling
- Efficient DNS resolution

## Architecture

### ThreatIntelModule Class
Main class that orchestrates all threat intelligence checks:
- `check_single_indicator()` - Check a single domain, URL, or IP
- `check_multiple_indicators()` - Check multiple indicators concurrently
- Internal caching and API key management

### ThreatIntelResult Class
Data class containing all threat intelligence results:
- Domain information
- IP address
- Domain age in days
- Safe Browsing threat status
- AbuseIPDB reputation data
- Overall risk level
- Error messages

### ThreatIntelCache Class
Thread-safe caching mechanism:
- TTL-based expiration (15 minutes)
- Thread-safe operations
- Automatic invalidation

## API Key Configuration

The module looks for the following environment variables:

```bash
export WHOISXMLAPI_KEY="your_whoisxmlapi_key_here"
export GOOGLE_SAFE_BROWSING_KEY="your_google_safe_browsing_key_here"
export ABUSEIPDB_KEY="your_abuseipdb_key_here"
```

Or use a `.env` file:
```env
WHOISXMLAPI_KEY=your_whoisxmlapi_key_here
GOOGLE_SAFE_BROWSING_KEY=your_google_safe_browsing_key_here
ABUSEIPDB_KEY=your_abuseipdb_key_here
```

## Usage Examples

### Basic Usage
```python
from threat_intel_module import ThreatIntelModule

module = ThreatIntelModule()

# Check a URL
result = module.check_single_indicator("https://suspicious-site.com", "url")
print(f"Risk Level: {result.risk_level}")
print(f"Domain Age: {result.domain_age_days} days")
print(f"Safe Browsing Threat: {result.is_safe_browsing_threat}")
print(f"AbuseIPDB Score: {result.abuseipdb_score}")

# Check a domain
result = module.check_single_indicator("suspicious-domain.com", "domain")
print(f"Risk Level: {result.risk_level}")

# Check an IP address
result = module.check_single_indicator("192.168.1.100", "ip")
print(f"Risk Level: {result.risk_level}")
print(f"AbuseIPDB Score: {result.abuseipdb_score}")

# Close resources when done
module.close()
```

### Multiple Indicators
```python
from threat_intel_module import ThreatIntelModule

module = ThreatIntelModule()

indicators = [
    ("https://legitimate-site.com", "url"),
    ("192.168.1.100", "ip"),
    ("trusted-domain.com", "domain")
]

results = module.check_multiple_indicators(indicators)
for result in results:
    print(f"Indicator: {result.domain or result.ip_address}, Risk: {result.risk_level}")

module.close()
```

### Async Usage
```python
import asyncio
from threat_intel_module import AsyncThreatIntelModule

async def check_threats():
    module = AsyncThreatIntelModule()
    
    # Async single check
    result = await module.check_single_indicator("https://suspicious-site.com", "url")
    print(f"Risk Level: {result.risk_level}")
    
    # Async multiple checks
    indicators = [
        ("https://site1.com", "url"),
        ("8.8.8.8", "ip")
    ]
    results = await module.check_multiple_indicators(indicators)
    
    for result in results:
        print(f"Risk: {result.risk_level}")
    
    module.close()

# Run the async function
asyncio.run(check_threats())
```

### Convenience Function
```python
from threat_intel_module import get_threat_intel_result

# Quick check for a single indicator
result = get_threat_intel_result("https://example.com", "url")
print(f"Risk Level: {result.risk_level}")
```

## Risk Assessment

The module calculates an overall risk level based on multiple factors:

- **Low Risk**: No threats detected, older domains, clean IP reputation
- **Medium Risk**: New domains (< 90 days), moderate IP reputation scores
- **High Risk**: New domains (< 30 days), high IP reputation scores, Safe Browsing threats
- **Critical Risk**: Multiple threat indicators, very recent domains, very high IP scores

## Error Handling

The module handles various error scenarios gracefully:

- Missing API keys: Continues operation with reduced functionality
- Network timeouts: Returns partial results with error messages
- Invalid domains: Handles DNS resolution failures
- API rate limits: Logs errors and continues
- Unexpected exceptions: Catches and logs without crashing

## Performance Considerations

- Results are cached for 15 minutes to reduce API calls
- Concurrent requests are processed efficiently
- DNS resolution is optimized
- Connection pooling reduces overhead

## Integration with PhishGuardAI

The threat intelligence module can be integrated with the existing PhishGuardAI system:

```python
# In the phishing detection pipeline
from threat_intel_module import ThreatIntelModule

def enhanced_phishing_detection(email_or_url):
    # Existing ML model prediction
    ml_prediction = run_ml_model(email_or_url)
    
    # Threat intelligence check
    threat_module = ThreatIntelModule()
    threat_result = threat_module.check_single_indicator(email_or_url)
    threat_module.close()
    
    # Combine results
    combined_risk = combine_ml_and_threat_intel(ml_prediction, threat_result)
    
    return combined_risk
```

## API Key Acquisition

### WHOISXML API
1. Sign up at https://whoisapi.com/
2. Navigate to the WHOIS API section
3. Copy your API key
4. Set as `WHOISXMLAPI_KEY` environment variable

### Google Safe Browsing API
1. Go to Google Cloud Console
2. Enable the Safe Browsing API
3. Create credentials and get API key
4. Set as `GOOGLE_SAFE_BROWSING_KEY` environment variable

### AbuseIPDB
1. Sign up at https://www.abuseipdb.com/
2. Navigate to the API section
3. Generate your API key
4. Set as `ABUSEIPDB_KEY` environment variable

## Security Best Practices

1. Never hardcode API keys in source code
2. Use environment variables or secure vaults
3. Rotate API keys regularly
4. Monitor API usage for anomalies
5. Use read-only API keys when possible
6. Implement proper error logging without exposing keys

## Production Deployment

For production use:

1. Set up environment variables securely
2. Configure appropriate caching TTL
3. Monitor API usage quotas
4. Implement alerting for API failures
5. Set up proper logging
6. Use SSL/TLS for all connections
7. Implement circuit breaker patterns for API calls

## Dependencies

- requests==2.31.0
- aiohttp==3.9.0
- python-dotenv==1.0.0
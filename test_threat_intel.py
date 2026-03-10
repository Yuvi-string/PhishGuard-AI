"""
Test script for Threat Intelligence Module
"""

from threat_intel_module import ThreatIntelModule, get_threat_intel_result
import os

def test_threat_intel_with_mock_keys():
    """Test threat intel module with mock keys to check structure"""
    print("Testing Threat Intelligence Module with mock API keys...")
    
    # Temporarily set mock API keys for testing
    os.environ["WHOISXMLAPI_KEY"] = "mock_whois_key"
    os.environ["GOOGLE_SAFE_BROWSING_KEY"] = "mock_safe_browsing_key"
    os.environ["ABUSEIPDB_KEY"] = "mock_abuseipdb_key"
    
    module = ThreatIntelModule()
    
    try:
        print("\n1. Testing with a safe domain (google.com)...")
        result = module.check_single_indicator("google.com", "domain")
        print(f"   Domain: {result.domain}")
        print(f"   Risk Level: {result.risk_level}")
        print(f"   Domain Age: {result.domain_age_days}")
        print(f"   IP Address: {result.ip_address}")
        print(f"   Errors: {result.error_messages}")
        
        print("\n2. Testing with a URL...")
        result = module.check_single_indicator("https://github.com", "url")
        print(f"   Domain: {result.domain}")
        print(f"   Risk Level: {result.risk_level}")
        print(f"   Safe Browsing Threat: {result.is_safe_browsing_threat}")
        print(f"   Safe Browsing Threat Types: {result.safe_browsing_threat_types}")
        print(f"   Errors: {result.error_messages}")
        
        print("\n3. Testing with an IP address...")
        result = module.check_single_indicator("8.8.8.8", "ip")
        print(f"   IP Address: {result.ip_address}")
        print(f"   Risk Level: {result.risk_level}")
        print(f"   AbuseIPDB Score: {result.abuseipdb_score}")
        print(f"   Errors: {result.error_messages}")
        
        print("\n4. Testing multiple indicators...")
        indicators = [
            ("google.com", "domain"),
            ("8.8.8.8", "ip"),
            ("https://github.com", "url")
        ]
        results = module.check_multiple_indicators(indicators)
        for i, result in enumerate(results):
            print(f"   Indicator {i+1}: {indicators[i][0]} ({indicators[i][1]}) - Risk: {result.risk_level}")
        
        print("\n5. Testing error handling with invalid domain...")
        result = module.check_single_indicator("thisdomaindefinitelydoesnotexist12345.com", "domain")
        print(f"   Domain: {result.domain}")
        print(f"   Risk Level: {result.risk_level}")
        print(f"   Errors: {result.error_messages}")
        
    except Exception as e:
        print(f"Error during testing: {e}")
    finally:
        module.close()

def test_without_keys():
    """Test threat intel module without API keys to check fail-safe handling"""
    print("\n" + "="*60)
    print("Testing Threat Intelligence Module WITHOUT API keys...")
    
    # Remove API keys to test fail-safe behavior
    if "WHOISXMLAPI_KEY" in os.environ:
        del os.environ["WHOISXMLAPI_KEY"]
    if "GOOGLE_SAFE_BROWSING_KEY" in os.environ:
        del os.environ["GOOGLE_SAFE_BROWSING_KEY"]
    if "ABUSEIPDB_KEY" in os.environ:
        del os.environ["ABUSEIPDB_KEY"]
    
    module = ThreatIntelModule()
    
    try:
        print("\n1. Testing with a domain without API keys...")
        result = module.check_single_indicator("google.com", "domain")
        print(f"   Domain: {result.domain}")
        print(f"   Risk Level: {result.risk_level}")
        print(f"   Domain Age: {result.domain_age_days}")
        print(f"   Errors: {result.error_messages}")
        print(f"   API Keys Available: {module.api_keys_available}")
        
        print("\n2. Testing with a URL without API keys...")
        result = module.check_single_indicator("https://github.com", "url")
        print(f"   Domain: {result.domain}")
        print(f"   Risk Level: {result.risk_level}")
        print(f"   Safe Browsing Threat: {result.is_safe_browsing_threat}")
        print(f"   Errors: {result.error_messages}")
        
        print("\n3. Testing with an IP without API keys...")
        result = module.check_single_indicator("8.8.8.8", "ip")
        print(f"   IP Address: {result.ip_address}")
        print(f"   Risk Level: {result.risk_level}")
        print(f"   AbuseIPDB Score: {result.abuseipdb_score}")
        print(f"   Errors: {result.error_messages}")
        
    except Exception as e:
        print(f"Error during testing: {e}")
    finally:
        module.close()

def test_caching():
    """Test caching functionality"""
    print("\n" + "="*60)
    print("Testing Threat Intelligence Module Caching...")
    
    # Set mock keys for this test
    os.environ["WHOISXMLAPI_KEY"] = "mock_whois_key"
    os.environ["GOOGLE_SAFE_BROWSING_KEY"] = "mock_safe_browsing_key"
    os.environ["ABUSEIPDB_KEY"] = "mock_abuseipdb_key"
    
    module = ThreatIntelModule()
    
    try:
        print("\n1. First check for google.com...")
        result1 = module.check_single_indicator("google.com", "domain")
        print(f"   Risk Level: {result1.risk_level}")
        
        print("\n2. Second check for google.com (should be cached)...")
        result2 = module.check_single_indicator("google.com", "domain")
        print(f"   Risk Level: {result2.risk_level}")
        
        print(f"\nResults are same: {result1.risk_level == result2.risk_level}")
        
    except Exception as e:
        print(f"Error during caching test: {e}")
    finally:
        module.close()

if __name__ == "__main__":
    print("PhishGuardAI Threat Intelligence Module Test Suite")
    print("="*60)
    
    test_threat_intel_with_mock_keys()
    test_without_keys()
    test_caching()
    
    print("\n" + "="*60)
    print("All tests completed! Note: This was a structural test.")
    print("Actual API keys are needed for real threat intelligence checks.")
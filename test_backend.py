"""
Test script for PhishGuardAI backend
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def get_token():
    """Get authentication token"""
    print("Getting authentication token...")
    # Send credentials as form data (FastAPI OAuth2 standard)
    response = requests.post(
        f"{BASE_URL}/token",
        data={
            "username": "admin",
            "password": "admin123!"
        }
    )
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        token_data = response.json()
        print(f"Token received: {token_data['token_type']} ***{token_data['access_token'][-10:]}")
        return token_data['access_token']
    else:
        print(f"Failed to get token: {response.text}")
        return None

def test_scan_email(token):
    """Test email scanning endpoint"""
    print("\nTesting email scan endpoint...")
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    email_data = {
        "subject": "Urgent: Verify Your Account",
        "body": "Dear customer, your account will be suspended unless you verify your credentials immediately. Click here to verify: http://suspicious-link.com"
    }
    
    response = requests.post(
        f"{BASE_URL}/scan/email",
        headers=headers,
        json=email_data
    )
    
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"Scan Result: Phishing={result['result']}, Confidence={result['confidence']}")
    else:
        print(f"Failed to scan email: {response.text}")

def test_scan_url(token):
    """Test URL scanning endpoint"""
    print("\nTesting URL scan endpoint...")
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    url_data = {
        "url": "https://paypal-security-update.com/account/verify"
    }
    
    response = requests.post(
        f"{BASE_URL}/scan/url",
        headers=headers,
        json=url_data
    )
    
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"Scan Result: Phishing={result['result']}, Confidence={result['confidence']}")
    else:
        print(f"Failed to scan URL: {response.text}")

def test_invalid_url():
    """Test invalid URL validation"""
    print("\nTesting invalid URL validation...")
    # Get token first
    response = requests.post(
        f"{BASE_URL}/token",
        data={
            "username": "admin",
            "password": "admin123!"
        }
    )
    
    if response.status_code == 200:
        token = response.json()['access_token']
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        
        # Try to scan an invalid URL
        url_data = {
            "url": "not-a-valid-url"
        }
        
        response = requests.post(
            f"{BASE_URL}/scan/url",
            headers=headers,
            json=url_data
        )
        
        print(f"Status: {response.status_code}")
        print(f"Expected validation error: {response.status_code == 422}")

if __name__ == "__main__":
    print("PhishGuardAI Backend Test Suite")
    print("="*50)
    
    # Test health endpoint
    test_health()
    
    # Get token
    token = get_token()
    
    if token:
        # Test email scanning
        test_scan_email(token)
        
        # Test URL scanning
        test_scan_url(token)
        
        # Test invalid URL validation
        test_invalid_url()
        
        print("\nAll tests completed!")
    else:
        print("Failed to authenticate, skipping further tests")
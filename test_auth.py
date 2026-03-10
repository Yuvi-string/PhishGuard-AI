"""
Test script for PhishGuardAI authentication module
"""

import requests
import json

BASE_URL = "http://localhost:8001"

def test_health():
    """Test health endpoint"""
    print("Testing health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
    except Exception as e:
        print(f"Health check failed: {e}")
    print()

def test_registration():
    """Test user registration"""
    print("Testing user registration...")
    user_data = {
        "username": "testuser",
        "email": "test@example.com",
        "password": "TestPass123!",
        "confirm_password": "TestPass123!"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/register", json=user_data)
        print(f"Registration Status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"User registered: {result['username']}")
        else:
            print(f"Registration failed: {response.text}")
    except Exception as e:
        print(f"Registration test failed: {e}")
    print()

def test_login():
    """Test user login"""
    print("Testing user login...")
    login_data = {
        "username": "admin",
        "password": "SecurePass123!"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/login", json=login_data)
        print(f"Login Status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"Login successful, access token: ***{result['access_token'][-10:]}")
            print(f"Refresh token: ***{result['refresh_token'][-10:]}")
            return result['access_token'], result['refresh_token']
        else:
            print(f"Login failed: {response.text}")
            return None, None
    except Exception as e:
        print(f"Login test failed: {e}")
        return None, None

def test_profile(access_token):
    """Test getting user profile"""
    if not access_token:
        print("Skipping profile test - no access token")
        return
        
    print("\nTesting profile endpoint...")
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    try:
        response = requests.get(f"{BASE_URL}/profile", headers=headers)
        print(f"Profile Status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"Profile retrieved: {result['username']}")
        else:
            print(f"Profile failed: {response.text}")
    except Exception as e:
        print(f"Profile test failed: {e}")

def test_invalid_login():
    """Test invalid login"""
    print("\nTesting invalid login...")
    login_data = {
        "username": "admin",
        "password": "wrongpassword"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/login", json=login_data)
        print(f"Invalid login Status: {response.status_code}")
        print(f"Expected failure: {response.status_code == 401}")
    except Exception as e:
        print(f"Invalid login test failed: {e}")

if __name__ == "__main__":
    print("PhishGuardAI Authentication Module Test Suite")
    print("="*60)
    
    # Test health endpoint
    test_health()
    
    # Test registration
    test_registration()
    
    # Test login
    access_token, refresh_token = test_login()
    
    # Test profile
    test_profile(access_token)
    
    # Test invalid login
    test_invalid_login()
    
    print("\nAuthentication module tests completed!")

import requests
import json
import time

BASE_URL = "http://localhost:8001"

def test_scan_url():
    print(f"Testing URL scan against {BASE_URL}...")
    try:
        # 1. Register/Login a test user
        username = "testuser_debug"
        password = "testpassword123"
        
        # Try to register (might fail if exists, that's fine)
        try:
            reg_resp = requests.post(f"{BASE_URL}/users/", json={"username": username, "email": "test@debug.com", "password": password})
        except:
            pass
            
        # Login
        data = {"username": username, "password": password}
        token_resp = requests.post(f"{BASE_URL}/token", data=data)
        
        if token_resp.status_code != 200:
            print(f"Login failed: {token_resp.text}")
            return

        token = token_resp.json()["access_token"]
        print(f"Got token: {token[:10]}...")
        
        # 2. Scan URL
        headers = {"Authorization": f"Bearer {token}"}
        payload = {"url": "https://new3.hdhub4u.fo/?utm=mn"}
        
        print("Sending scan request...")
        response = requests.post(f"{BASE_URL}/scan/url", json=payload, headers=headers)
        
        print(f"Status Code: {response.status_code}")
        try:
            print(f"Response: {json.dumps(response.json(), indent=2)}")
        except:
            print(f"Raw Response: {response.text}")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_scan_url()

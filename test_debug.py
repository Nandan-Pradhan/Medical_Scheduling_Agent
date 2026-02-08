import requests
import json

# Test the API endpoint directly
print("Testing API endpoint...")
url = "http://localhost:5000/api/start_conversation"

# Test data
test_data = {"name": "Test Patient", "dob": "1990-01-01"}

try:
    response = requests.post(url, json=test_data, timeout=5)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")
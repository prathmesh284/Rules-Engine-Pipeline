"""Quick test of the pipeline endpoint."""

import requests
import json

url = "http://127.0.0.1:8000/pipeline/run"
payload = {
    "user_id": "U-PRIYA",
    "org_id": "supra"
}

print("Testing pipeline endpoint...")
print(f"URL: {url}")
print(f"Payload: {json.dumps(payload, indent=2)}\n")

try:
    response = requests.post(url, json=payload)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(json.dumps(result, indent=2))
except Exception as e:
    print(f"Error: {e}")

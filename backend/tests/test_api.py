import requests

BASE_URL = "http://127.0.0.1:5000"

# 1. Test /generate-dataset
print("=== Testing /generate-dataset ===")
generate_payload = {
    "prompt": "Generate 3 startup ideas related to AI",
    "num_samples": 3
}

response = requests.post(f"{BASE_URL}/generate-dataset", json=generate_payload)
print("Status:", response.status_code)
print("Response:", response.json())

# 2. Test /datasets
print("\n=== Testing /datasets ===")
response = requests.get(f"{BASE_URL}/datasets")
print("Status:", response.status_code)
print("Response:", response.json())

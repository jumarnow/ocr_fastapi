#!/usr/bin/env python3
"""
Test script untuk OCR API endpoint
"""
import requests
import json

BASE_URL = "http://localhost:8181"

print("=" * 60)
print("Testing OCR API Endpoint")
print("=" * 60)

# 1. Test Health Check
print("\n1. Testing Health Check...")
response = requests.get(f"{BASE_URL}/api/ocr/health")
print(f"Status Code: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")

# 2. Test OCR dengan file upload
print("\n2. Testing OCR dengan file upload...")
with open('test_image.png', 'rb') as f:
    files = {'file': ('test_image.png', f, 'image/png')}
    data = {'language': 'eng'}
    response = requests.post(f"{BASE_URL}/api/ocr", files=files, data=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

# 3. Test OCR dengan image URL (example.com image)
print("\n3. Testing OCR dengan image URL...")
data = {
    'image_url': 'https://via.placeholder.com/350x150/FFFFFF/000000?text=Sample+Text',
    'language': 'eng'
}
response = requests.post(f"{BASE_URL}/api/ocr", data=data)
print(f"Status Code: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")

# 4. Test error handling - no input
print("\n4. Testing error handling (no input)...")
response = requests.post(f"{BASE_URL}/api/ocr", data={'language': 'eng'})
print(f"Status Code: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")

print("\n" + "=" * 60)
print("Testing selesai!")
print("=" * 60)

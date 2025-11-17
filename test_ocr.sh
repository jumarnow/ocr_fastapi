#!/bin/bash

# Test OCR API dengan berbagai metode

echo "======================================"
echo "Testing OCR API Endpoint"
echo "======================================"

# 1. Health Check
echo -e "\n1. Health Check:"
curl -s http://localhost:8181/api/ocr/health | python3 -m json.tool

# 2. Upload file
echo -e "\n2. Test Upload File (PNG):"
curl -s -X POST "http://localhost:8181/api/ocr" \
  -F "file=@test_image.png" \
  -F "language=eng" | python3 -m json.tool

# 3. Test dengan bahasa Indonesia (jika ada gambar dengan teks Indonesia)
# echo -e "\n3. Test Upload File dengan Bahasa Indonesia:"
# curl -s -X POST "http://localhost:8181/api/ocr" \
#   -F "file=@test_indo.png" \
#   -F "language=ind" | python3 -m json.tool

# 4. Test error handling - no input
echo -e "\n4. Test Error Handling (No Input):"
curl -s -X POST "http://localhost:8181/api/ocr" \
  -F "language=eng" | python3 -m json.tool

echo -e "\n======================================"
echo "Testing selesai!"
echo "======================================"

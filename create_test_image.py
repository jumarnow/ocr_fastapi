#!/usr/bin/env python3
"""
Script untuk membuat test image dengan teks
"""
from PIL import Image, ImageDraw, ImageFont

# Buat image putih dengan teks hitam
img = Image.new('RGB', (800, 200), color='white')
d = ImageDraw.Draw(img)

# Tambahkan teks
text = "Hello World OCR Test\nTesting pytesseract"
d.text((50, 50), text, fill='black')

# Save image
img.save('test_image.png')
print("Test image created: test_image.png")

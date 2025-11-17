# FastAPI Starter with OCR 🚀

FastAPI application dengan fitur OCR (Optical Character Recognition) menggunakan pytesseract.

## ✨ Features

- ✅ FastAPI REST API
- ✅ OCR Text Extraction dari gambar
- ✅ Multiple input methods: File Upload, URL, Base64
- ✅ Multi-language support (Indonesia & English)
- ✅ Comprehensive error handling
- ✅ Interactive API docs (Swagger UI)
- ✅ Health check endpoint

## 📋 Requirements

- Python 3.9+
- Tesseract OCR
- Dependencies di `requirements.txt`

## 🛠️ Installation

### 1. Install Tesseract OCR

**macOS:**
```bash
brew install tesseract
brew install tesseract-lang  # Untuk bahasa tambahan
```

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
sudo apt-get install tesseract-ocr-ind tesseract-ocr-eng
```

**Windows:**
Download dari: https://github.com/UB-Mannheim/tesseract/wiki

### 2. Install Python Dependencies

```bash
pip3 install -r requirements.txt
```

### 3. Verifikasi Instalasi

```bash
tesseract --version
tesseract --list-langs
```

## 🚀 Running the Server

```bash
# Jalankan server
python3 server.py

# Atau dengan uvicorn
uvicorn main:app --reload --host 0.0.0.0 --port 8181
```

Server berjalan di: **http://localhost:8181**

API Docs: **http://localhost:8181/docs**

## 📡 API Endpoints

### 1. Health Check

**GET** `/api/ocr/health`

Check status OCR service.

```bash
curl http://localhost:8181/api/ocr/health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "OCR",
  "engine": "pytesseract",
  "tesseract_version": "5.5.1",
  "supported_languages": ["ind", "eng"],
  "max_file_size_mb": 5.0
}
```

### 2. OCR Text Extraction

**POST** `/api/ocr`

Extract text dari gambar.

#### Parameters:
- `file` (optional): Upload file gambar
- `image_url` (optional): URL gambar
- `image_base64` (optional): Base64 encoded image
- `language` (default: "ind"): Kode bahasa (ind/eng)

**Input Priority:** File > Base64 > URL

#### Example 1: Upload File

```bash
curl -X POST "http://localhost:8181/api/ocr" \
  -F "file=@image.jpg" \
  -F "language=ind"
```

#### Example 2: Image URL

```bash
curl -X POST "http://localhost:8181/api/ocr" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "image_url=https://example.com/image.jpg" \
  -d "language=eng"
```

#### Example 3: Base64

```bash
curl -X POST "http://localhost:8181/api/ocr" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "image_base64=iVBORw0KGgo..." \
  -d "language=ind"
```

**Success Response:**
```json
{
  "success": true,
  "engine": "pytesseract",
  "language": "ind",
  "text": "Teks hasil OCR dari gambar",
  "confidence": 0.92,
  "processing_time_ms": 234.56
}
```

**Error Response:**
```json
{
  "success": false,
  "error_code": "INVALID_INPUT",
  "message": "Format file tidak didukung",
  "details": {}
}
```

## 🧪 Testing

### Quick Test

```bash
# Buat test image
python3 create_test_image.py

# Test dengan Python script
python3 test_ocr.py

# Test dengan bash script
./test_ocr.sh
```

### Test Manual dengan curl

```bash
# Health check
curl http://localhost:8181/api/ocr/health | python3 -m json.tool

# Upload file
curl -X POST "http://localhost:8181/api/ocr" \
  -F "file=@test_image.png" \
  -F "language=eng" | python3 -m json.tool
```

## 📁 Project Structure

```
starter-fastapi/
├── main.py                    # Main FastAPI application
├── server.py                  # Entry point
├── app/
│   ├── models/
│   │   └── ocr_models.py     # Pydantic models
│   ├── routers/
│   │   └── ocr.py            # OCR endpoints
│   └── services/
│       └── ocr_service.py    # OCR business logic
├── requirements.txt          # Python dependencies
├── create_test_image.py      # Create test image
├── test_ocr.py              # Python test script
├── test_ocr.sh              # Bash test script
├── OCR_SETUP_GUIDE.md       # Detailed setup guide
└── README.md                # This file
```

## 🔧 Configuration

### Max File Size

Edit `app/routers/ocr.py`:
```python
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
```

### Supported Languages

Edit `app/services/ocr_service.py`:
```python
LANGUAGE_MAP = {
    'ind': 'ind',  # Indonesia
    'eng': 'eng',  # English
    'fra': 'fra',  # French (install tesseract-ocr-fra)
}
```

### Supported Image Formats

JPG, JPEG, PNG, BMP, TIFF, GIF, WebP

## ⚠️ Error Codes

| Error Code | Status | Description |
|------------|--------|-------------|
| `NO_INPUT` | 400 | Tidak ada input gambar |
| `FILE_TOO_LARGE` | 400 | File > 5MB |
| `EMPTY_FILE` | 400 | File kosong |
| `INVALID_INPUT` | 400 | Format tidak didukung |
| `OCR_FAILED` | 500 | Gagal proses OCR |
| `INTERNAL_ERROR` | 500 | Error server |

## 🐳 Docker (Optional)

```dockerfile
FROM python:3.10-slim

# Install tesseract
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    tesseract-ocr-ind \
    tesseract-ocr-eng \
    && rm -rf /var/lib/apt/lists/*

# Install Python deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app
COPY . /app
WORKDIR /app

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8181"]
```

## 📚 Documentation

- **Interactive API Docs**: http://localhost:8181/docs
- **ReDoc**: http://localhost:8181/redoc
- **Detailed Guide**: [OCR_SETUP_GUIDE.md](OCR_SETUP_GUIDE.md)

## 🎯 Tips & Best Practices

1. **Better OCR Accuracy:**
   - Gunakan gambar berkualitas tinggi
   - Pastikan teks jelas dan kontras tinggi
   - Crop area yang berisi teks saja

2. **Performance:**
   - Resize gambar besar sebelum OCR (~1500-2000px optimal)
   - Implement caching untuk hasil OCR

3. **Production:**
   - Gunakan async processing untuk file besar
   - Add rate limiting
   - Implement authentication (API key/JWT)

## 🤝 Contributing

Silakan buat issue atau pull request untuk improvement.

## 📄 License

MIT License - see LICENSE file

## 👨‍💻 Author

Created with ❤️ using FastAPI & Tesseract OCR

---

**Happy Coding!** 🚀

# OCR API - Setup & Usage Guide

## 📋 Penjelasan Singkat

Saya telah menambahkan fitur OCR (Optical Character Recognition) ke FastAPI project Anda dengan struktur yang rapi dan profesional:

### ✅ Yang Sudah Dibuat:

1. **`app/models/ocr_models.py`** - Pydantic models untuk request/response
2. **`app/services/ocr_service.py`** - Service layer untuk logika OCR
3. **`app/routers/ocr.py`** - Router dengan endpoint POST /api/ocr
4. **Updated `app.py`** - Menambahkan OCR router dan logging
5. **Updated `requirements.txt`** - Menambahkan pytesseract & Pillow

---

## 🚀 Instalasi & Setup

### Step 1: Install Tesseract OCR (System Dependency)

#### macOS:
```bash
brew install tesseract
brew install tesseract-lang  # Untuk bahasa tambahan
```

#### Ubuntu/Debian:
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
sudo apt-get install tesseract-ocr-ind  # Bahasa Indonesia
sudo apt-get install tesseract-ocr-eng  # Bahasa Inggris
```

#### Windows:
Download installer dari: https://github.com/UB-Mannheim/tesseract/wiki
Tambahkan ke PATH: `C:\Program Files\Tesseract-OCR`

### Step 2: Install Python Dependencies

```bash
pip3 install -r requirements.txt
```

Dependencies yang ditambahkan:
- `pytesseract==0.3.10` - Python wrapper untuk Tesseract
- `Pillow==10.0.0` - Image processing library

### Step 3: Verifikasi Instalasi

```bash
# Cek tesseract terinstall
tesseract --version

# Cek bahasa yang tersedia
tesseract --list-langs
```

---

## 🎯 Menjalankan Server

```bash
# Jalankan server
python3 server.py

# Atau gunakan uvicorn langsung
uvicorn app:app --reload --host 0.0.0.0 --port 8181
```

Server akan berjalan di: **http://localhost:8181**

Dokumentasi API: **http://localhost:8181/docs**

---

## 📡 Endpoint OCR

### **POST /api/ocr**

Extract text dari gambar menggunakan OCR.

**Input Priority:**
1. `file` (multipart upload) - **Prioritas tertinggi**
2. `image_base64` (string) - Prioritas kedua
3. `image_url` (string) - Prioritas ketiga

**Parameters:**
- `file` (optional): Upload file gambar
- `image_url` (optional): URL gambar
- `image_base64` (optional): Base64 encoded image
- `language` (default: "ind"): Kode bahasa (ind/eng)

**Max File Size:** 5MB

**Supported Formats:** JPG, JPEG, PNG, BMP, TIFF, GIF, WebP

---

## 🧪 Contoh Request

### 1️⃣ Upload File (Multipart Form-Data)

```bash
# Upload gambar dari file lokal
curl -X POST "http://localhost:8181/api/ocr" \
  -F "file=@/path/to/image.jpg" \
  -F "language=ind"
```

**Response Success:**
```json
{
  "success": true,
  "engine": "pytesseract",
  "language": "ind",
  "text": "Contoh teks yang berhasil dibaca dari gambar\nBaris kedua teks",
  "confidence": 0.92,
  "processing_time_ms": 234.56
}
```

### 2️⃣ Upload via URL

```bash
curl -X POST "http://localhost:8181/api/ocr" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "image_url=https://example.com/image.jpg" \
  -d "language=eng"
```

### 3️⃣ Upload via Base64

```bash
curl -X POST "http://localhost:8181/api/ocr" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "image_base64=iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==" \
  -d "language=ind"
```

### 4️⃣ Test dengan Python

```python
import requests

# Upload file
with open('image.jpg', 'rb') as f:
    files = {'file': f}
    data = {'language': 'ind'}
    response = requests.post('http://localhost:8181/api/ocr', files=files, data=data)
    print(response.json())

# Upload via URL
data = {
    'image_url': 'https://example.com/image.jpg',
    'language': 'eng'
}
response = requests.post('http://localhost:8181/api/ocr', data=data)
print(response.json())
```

### 5️⃣ Test dengan JavaScript/Fetch

```javascript
// Upload file
const formData = new FormData();
formData.append('file', fileInput.files[0]);
formData.append('language', 'ind');

fetch('http://localhost:8181/api/ocr', {
  method: 'POST',
  body: formData
})
.then(response => response.json())
.then(data => console.log(data));

// Upload via URL
const urlData = new URLSearchParams({
  image_url: 'https://example.com/image.jpg',
  language: 'eng'
});

fetch('http://localhost:8181/api/ocr', {
  method: 'POST',
  body: urlData
})
.then(response => response.json())
.then(data => console.log(data));
```

---

## ❌ Response Error

**Error Format:**
```json
{
  "success": false,
  "error_code": "ERROR_CODE",
  "message": "Penjelasan error",
  "details": {}
}
```

**Error Codes:**

| Error Code | Status | Deskripsi |
|------------|--------|-----------|
| `NO_INPUT` | 400 | Tidak ada input gambar yang diberikan |
| `FILE_TOO_LARGE` | 400 | File melebihi 5MB |
| `EMPTY_FILE` | 400 | File yang diupload kosong |
| `INVALID_INPUT` | 400 | Format file tidak didukung atau input invalid |
| `OCR_FAILED` | 500 | Gagal melakukan OCR |
| `INTERNAL_ERROR` | 500 | Error internal server |

**Contoh Error Response:**
```json
{
  "success": false,
  "error_code": "FILE_TOO_LARGE",
  "message": "File terlalu besar. Maksimal 5MB",
  "details": {
    "file_size": 6291456,
    "max_size": 5242880
  }
}
```

---

## 🏥 Health Check Endpoint

### **GET /api/ocr/health**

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
  "tesseract_version": "5.3.0",
  "supported_languages": ["ind", "eng"],
  "max_file_size_mb": 5.0
}
```

---

## 🎨 Fitur-Fitur

### ✅ Yang Sudah Diimplementasi:

1. **Multiple Input Methods**
   - ✅ File upload (multipart/form-data)
   - ✅ Image URL (download otomatis)
   - ✅ Base64 encoded image

2. **Input Priority System**
   - Prioritas: File > Base64 > URL
   - Hanya proses satu input terbaik

3. **Validasi Lengkap**
   - ✅ File size limit (5MB)
   - ✅ Format validation (JPG, PNG, BMP, TIFF, GIF, WebP)
   - ✅ Empty file check
   - ✅ Corrupt image detection

4. **Text Normalization**
   - ✅ Trim whitespace berlebih
   - ✅ Hapus multiple newlines
   - ✅ Clean output

5. **Confidence Score**
   - ✅ Kalkulasi rata-rata confidence dari word detection
   - ✅ Normalized ke 0-1 scale

6. **Error Handling**
   - ✅ Comprehensive error codes
   - ✅ Detailed error messages
   - ✅ Logging untuk debugging

7. **Multi-Language Support**
   - ✅ Indonesia (ind)
   - ✅ English (eng)
   - ✅ Mudah ditambah bahasa lain

8. **Performance Monitoring**
   - ✅ Processing time tracking (ms)

---

## 🔧 Konfigurasi

### Ubah Max File Size

Edit `app/routers/ocr.py`:
```python
MAX_FILE_SIZE = 10 * 1024 * 1024  # Ubah ke 10MB
```

### Tambah Bahasa Baru

Edit `app/services/ocr_service.py`:
```python
LANGUAGE_MAP = {
    'ind': 'ind',
    'eng': 'eng',
    'fra': 'fra',  # French
    'deu': 'deu',  # German
    # dst...
}
```

Pastikan bahasa terinstall di tesseract:
```bash
# Ubuntu
sudo apt-get install tesseract-ocr-fra

# macOS (via brew)
brew install tesseract-lang
```

---

## 🐳 Tips untuk Docker

Jika nanti deploy ke Docker, tambahkan di `Dockerfile`:

```dockerfile
FROM python:3.10-slim

# Install tesseract
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    tesseract-ocr-ind \
    tesseract-ocr-eng \
    && rm -rf /var/lib/apt/lists/*

# Copy & install requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app
COPY . /app
WORKDIR /app

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8181"]
```

---

## 📊 Performance Tips

### 1. **Caching (untuk production)**
Jika volume tinggi, pertimbangkan:
- Cache hasil OCR dengan hash gambar
- Redis untuk caching

### 2. **Async Processing**
Untuk file besar atau batch processing:
- Gunakan background tasks (FastAPI BackgroundTasks)
- Atau queue system (Celery, RQ)

### 3. **Image Preprocessing**
Untuk hasil lebih baik:
- Resize image sebelum OCR (optimal ~1500-2000px)
- Convert ke grayscale
- Apply thresholding untuk kontras lebih baik

Contoh preprocessing bisa ditambahkan di `ocr_service.py`:
```python
def preprocess_image(image: Image.Image) -> Image.Image:
    # Convert to grayscale
    image = image.convert('L')
    # Resize jika terlalu besar
    if image.width > 2000:
        ratio = 2000 / image.width
        new_size = (2000, int(image.height * ratio))
        image = image.resize(new_size, Image.LANCZOS)
    return image
```

---

## 🧪 Testing

Test endpoint di browser: **http://localhost:8181/docs**

FastAPI menyediakan interactive API documentation (Swagger UI) untuk test langsung dari browser.

---

## 📝 Troubleshooting

### Error: "Tesseract not found"
```bash
# Pastikan tesseract terinstall
tesseract --version

# macOS: tambahkan ke PATH jika perlu
export PATH="/usr/local/bin:$PATH"

# Atau set path manual di code (ocr_service.py):
pytesseract.pytesseract.tesseract_cmd = r'/usr/local/bin/tesseract'
```

### Error: "TesseractNotFoundError"
Install tesseract sesuai OS Anda (lihat Step 1 di atas).

### Error: Language not found
```bash
# Install bahasa yang dibutuhkan
# macOS
brew install tesseract-lang

# Ubuntu
sudo apt-get install tesseract-ocr-ind
```

### Low Accuracy
- Gunakan gambar dengan resolusi tinggi
- Pastikan teks jelas dan kontras tinggi
- Crop gambar agar hanya text area
- Coba preprocessing (grayscale, threshold)

---

## 📚 Struktur Project Final

```
starter-fastapi/
├── app/
│   ├── __init__.py
│   ├── models/
│   │   ├── __init__.py
│   │   └── ocr_models.py          # Pydantic models
│   ├── routers/
│   │   ├── __init__.py
│   │   └── ocr.py                 # OCR endpoints
│   └── services/
│       ├── __init__.py
│       └── ocr_service.py         # OCR logic
├── bin/
│   ├── dev
│   ├── install
│   └── start
├── app.py                         # Main FastAPI app (updated)
├── server.py                      # Entry point
├── requirements.txt               # Updated dengan OCR deps
├── README.md
└── LICENSE
```

---

## 🎯 Next Steps (Opsional)

Jika ingin lebih advance:

1. **Rate Limiting** - Batasi request per IP
2. **Authentication** - API key atau JWT
3. **Batch Processing** - Upload multiple images
4. **Webhook** - Callback setelah OCR selesai
5. **PDF Support** - OCR dari PDF multi-page
6. **Output Formats** - Export ke TXT, JSON, CSV
7. **Advanced OCR** - Gunakan EasyOCR untuk deep learning approach

---

## 📞 Support

Jika ada error atau pertanyaan:
1. Check logs di terminal
2. Lihat response error code & message
3. Test health check endpoint: `/api/ocr/health`

Selamat mencoba! 🚀

"""
OCR Service menggunakan pytesseract
Menangani proses OCR dari berbagai input (file, base64, URL)
"""
import logging
import tempfile
import base64
import httpx
from pathlib import Path
from typing import Optional, Tuple
from PIL import Image
import pytesseract
import io

# Setup logging
logger = logging.getLogger(__name__)


class OCRService:
    """Service untuk melakukan OCR pada gambar"""
    
    # Supported image formats
    SUPPORTED_FORMATS = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.gif', '.webp'}
    
    # Language mapping (tambahkan sesuai kebutuhan)
    LANGUAGE_MAP = {
        'ind': 'ind',  # Indonesia
        'eng': 'eng',  # English
        'id': 'ind',   # Alias untuk Indonesia
        'en': 'eng'    # Alias untuk English
    }
    
    def __init__(self):
        """Initialize OCR service"""
        # Cek apakah tesseract terinstall
        try:
            pytesseract.get_tesseract_version()
            logger.info("Tesseract OCR initialized successfully")
        except Exception as e:
            logger.error(f"Tesseract not found: {e}")
            raise RuntimeError(
                "Tesseract OCR not installed. "
                "Install dengan: brew install tesseract (macOS) atau apt-get install tesseract-ocr (Ubuntu)"
            )
    
    def validate_image(self, image_path: Path) -> None:
        """
        Validasi apakah file adalah gambar yang valid
        
        Args:
            image_path: Path ke file gambar
            
        Raises:
            ValueError: Jika format tidak didukung atau file corrupt
        """
        if image_path.suffix.lower() not in self.SUPPORTED_FORMATS:
            raise ValueError(
                f"Format file tidak didukung. Gunakan: {', '.join(self.SUPPORTED_FORMATS)}"
            )
        
        try:
            # Coba buka image untuk validasi
            with Image.open(image_path) as img:
                img.verify()
        except Exception as e:
            raise ValueError(f"File gambar corrupt atau tidak valid: {str(e)}")
    
    def normalize_text(self, text: str) -> str:
        """
        Normalisasi hasil OCR
        - Trim whitespace berlebih
        - Ganti multiple newlines dengan single newline
        
        Args:
            text: Teks hasil OCR
            
        Returns:
            Teks yang sudah dinormalisasi
        """
        # Trim whitespace di setiap baris
        lines = [line.strip() for line in text.split('\n')]
        # Hapus baris kosong beruntun
        normalized = []
        prev_empty = False
        for line in lines:
            if line:
                normalized.append(line)
                prev_empty = False
            elif not prev_empty:
                normalized.append('')
                prev_empty = True
        
        return '\n'.join(normalized).strip()
    
    def get_language_code(self, language: str) -> str:
        """
        Convert language input ke kode tesseract
        
        Args:
            language: Input bahasa dari user
            
        Returns:
            Kode bahasa untuk tesseract
        """
        lang = language.lower()
        return self.LANGUAGE_MAP.get(lang, 'eng')  # Default ke English
    
    async def download_image_from_url(self, url: str) -> bytes:
        """
        Download gambar dari URL
        
        Args:
            url: URL gambar
            
        Returns:
            Bytes dari gambar
            
        Raises:
            ValueError: Jika gagal download atau URL invalid
        """
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(url)
                response.raise_for_status()
                
                # Validasi content type
                content_type = response.headers.get('content-type', '')
                if not content_type.startswith('image/'):
                    raise ValueError(f"URL tidak mengembalikan gambar (content-type: {content_type})")
                
                return response.content
        except httpx.HTTPError as e:
            raise ValueError(f"Gagal download gambar dari URL: {str(e)}")
        except Exception as e:
            raise ValueError(f"Error saat download gambar: {str(e)}")
    
    def decode_base64_image(self, base64_string: str) -> bytes:
        """
        Decode base64 string menjadi bytes
        
        Args:
            base64_string: String base64 (bisa dengan atau tanpa prefix)
            
        Returns:
            Bytes dari gambar
            
        Raises:
            ValueError: Jika base64 invalid
        """
        try:
            # Hapus prefix jika ada (data:image/png;base64,...)
            if ',' in base64_string:
                base64_string = base64_string.split(',', 1)[1]
            
            return base64.b64decode(base64_string)
        except Exception as e:
            raise ValueError(f"Base64 string invalid: {str(e)}")
    
    def perform_ocr(
        self, 
        image_bytes: bytes, 
        language: str = 'ind'
    ) -> Tuple[str, Optional[float]]:
        """
        Perform OCR pada image bytes
        
        Args:
            image_bytes: Bytes dari gambar
            language: Kode bahasa untuk OCR
            
        Returns:
            Tuple (teks hasil OCR, confidence score)
            
        Raises:
            RuntimeError: Jika OCR gagal
        """
        try:
            # Convert bytes ke PIL Image
            image = Image.open(io.BytesIO(image_bytes))
            
            # Get language code
            lang_code = self.get_language_code(language)
            
            # Perform OCR
            text = pytesseract.image_to_string(image, lang=lang_code)
            
            # Get confidence (optional - butuh pytesseract.image_to_data)
            confidence = None
            try:
                data = pytesseract.image_to_data(image, lang=lang_code, output_type=pytesseract.Output.DICT)
                # Hitung rata-rata confidence dari semua word yang terdeteksi
                confidences = [int(conf) for conf in data['conf'] if conf != '-1']
                if confidences:
                    confidence = sum(confidences) / len(confidences) / 100  # Normalize to 0-1
            except Exception as e:
                logger.warning(f"Gagal mendapatkan confidence score: {e}")
            
            # Normalize text
            normalized_text = self.normalize_text(text)
            
            return normalized_text, confidence
            
        except Exception as e:
            logger.error(f"OCR failed: {e}")
            raise RuntimeError(f"Gagal melakukan OCR: {str(e)}")
    
    async def process_image_file(
        self, 
        file_bytes: bytes,
        filename: str,
        language: str = 'ind'
    ) -> Tuple[str, Optional[float]]:
        """
        Process gambar dari uploaded file
        
        Args:
            file_bytes: Bytes dari file yang diupload
            filename: Nama file untuk validasi extension
            language: Bahasa untuk OCR
            
        Returns:
            Tuple (teks hasil OCR, confidence score)
        """
        # Validasi extension
        file_ext = Path(filename).suffix.lower()
        if file_ext not in self.SUPPORTED_FORMATS:
            raise ValueError(
                f"Format file tidak didukung: {file_ext}. "
                f"Gunakan: {', '.join(self.SUPPORTED_FORMATS)}"
            )
        
        return self.perform_ocr(file_bytes, language)
    
    async def process_image_url(
        self,
        url: str,
        language: str = 'ind'
    ) -> Tuple[str, Optional[float]]:
        """
        Process gambar dari URL
        
        Args:
            url: URL gambar
            language: Bahasa untuk OCR
            
        Returns:
            Tuple (teks hasil OCR, confidence score)
        """
        image_bytes = await self.download_image_from_url(url)
        return self.perform_ocr(image_bytes, language)
    
    async def process_image_base64(
        self,
        base64_string: str,
        language: str = 'ind'
    ) -> Tuple[str, Optional[float]]:
        """
        Process gambar dari base64 string
        
        Args:
            base64_string: String base64 dari gambar
            language: Bahasa untuk OCR
            
        Returns:
            Tuple (teks hasil OCR, confidence score)
        """
        image_bytes = self.decode_base64_image(base64_string)
        return self.perform_ocr(image_bytes, language)


# Singleton instance
ocr_service = OCRService()

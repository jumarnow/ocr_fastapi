"""
Pydantic models untuk OCR API
"""
from typing import Optional
from pydantic import BaseModel, Field


class OCRRequest(BaseModel):
    """Model untuk request OCR (optional fields untuk base64/URL)"""
    image_url: Optional[str] = Field(None, description="URL gambar untuk di-OCR")
    image_base64: Optional[str] = Field(None, description="Base64 encoded image")
    language: str = Field("ind", description="Kode bahasa (ind/eng)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "image_url": "https://example.com/image.jpg",
                "language": "ind"
            }
        }


class OCRSuccessResponse(BaseModel):
    """Response sukses dari OCR"""
    success: bool = True
    engine: str = Field(description="OCR engine yang digunakan")
    language: str = Field(description="Bahasa yang digunakan")
    text: str = Field(description="Teks hasil OCR")
    confidence: Optional[float] = Field(None, description="Confidence score (0-1)")
    processing_time_ms: float = Field(description="Waktu proses dalam milliseconds")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "engine": "pytesseract",
                "language": "ind",
                "text": "Contoh teks hasil OCR",
                "confidence": 0.92,
                "processing_time_ms": 123.45
            }
        }


class OCRErrorResponse(BaseModel):
    """Response error dari OCR"""
    success: bool = False
    error_code: str = Field(description="Kode error")
    message: str = Field(description="Pesan error")
    details: dict = Field(default_factory=dict, description="Detail tambahan error")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": False,
                "error_code": "INVALID_IMAGE",
                "message": "Format file tidak didukung",
                "details": {}
            }
        }

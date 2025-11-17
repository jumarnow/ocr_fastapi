"""
OCR Router - Endpoint untuk OCR API
Mendukung input: multipart file upload, image URL, dan base64
"""
import logging
import time
from typing import Optional
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, status
from fastapi.responses import JSONResponse

from app.models.ocr_models import OCRRequest, OCRSuccessResponse, OCRErrorResponse
from app.services.ocr_service import ocr_service

# Setup logging
logger = logging.getLogger(__name__)

# Create router
router = APIRouter()

# Config
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB


@router.post(
    "/ocr",
    response_model=OCRSuccessResponse,
    responses={
        400: {"model": OCRErrorResponse, "description": "Bad Request"},
        500: {"model": OCRErrorResponse, "description": "Internal Server Error"}
    },
    summary="OCR - Extract text from image",
    description="""
    Extract text dari gambar menggunakan OCR (Optical Character Recognition).
    
    **Input Priority:**
    1. File upload (multipart/form-data) - prioritas tertinggi
    2. Base64 encoded image
    3. Image URL
    
    **Supported Formats:** JPG, PNG, BMP, TIFF, GIF, WebP
    
    **Supported Languages:** ind (Indonesia), eng (English)
    
    **Max File Size:** 5MB
    """
)
async def ocr_endpoint(
    file: Optional[UploadFile] = File(None, description="Upload file gambar"),
    image_url: Optional[str] = Form(None, description="URL gambar"),
    image_base64: Optional[str] = Form(None, description="Base64 encoded image"),
    language: str = Form("ind", description="Kode bahasa (ind/eng)")
):
    """
    Endpoint OCR untuk extract teks dari gambar
    
    Args:
        file: Upload file gambar (prioritas 1)
        image_url: URL gambar (prioritas 2)
        image_base64: Base64 string gambar (prioritas 3)
        language: Bahasa untuk OCR (default: ind)
    
    Returns:
        OCRSuccessResponse dengan hasil OCR
    
    Raises:
        HTTPException: 400 untuk bad request, 500 untuk internal error
    """
    start_time = time.time()
    
    try:
        text = None
        confidence = None
        
        # Prioritas 1: File upload
        if file:
            logger.info(f"Processing uploaded file: {file.filename}")
            
            # Validasi file size
            contents = await file.read()
            if len(contents) > MAX_FILE_SIZE:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail={
                        "success": False,
                        "error_code": "FILE_TOO_LARGE",
                        "message": f"File terlalu besar. Maksimal {MAX_FILE_SIZE / 1024 / 1024}MB",
                        "details": {"file_size": len(contents), "max_size": MAX_FILE_SIZE}
                    }
                )
            
            # Validasi bahwa file tidak kosong
            if len(contents) == 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail={
                        "success": False,
                        "error_code": "EMPTY_FILE",
                        "message": "File kosong",
                        "details": {}
                    }
                )
            
            text, confidence = await ocr_service.process_image_file(
                file_bytes=contents,
                filename=file.filename,
                language=language
            )
        
        # Prioritas 2: Base64
        elif image_base64:
            logger.info("Processing base64 image")
            text, confidence = await ocr_service.process_image_base64(
                base64_string=image_base64,
                language=language
            )
        
        # Prioritas 3: URL
        elif image_url:
            logger.info(f"Processing image from URL: {image_url}")
            text, confidence = await ocr_service.process_image_url(
                url=image_url,
                language=language
            )
        
        # Tidak ada input
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "success": False,
                    "error_code": "NO_INPUT",
                    "message": "Tidak ada input gambar. Gunakan file, image_url, atau image_base64",
                    "details": {}
                }
            )
        
        # Hitung processing time
        processing_time_ms = (time.time() - start_time) * 1000
        
        # Return success response
        return OCRSuccessResponse(
            success=True,
            engine="pytesseract",
            language=language,
            text=text,
            confidence=confidence,
            processing_time_ms=round(processing_time_ms, 2)
        )
    
    except HTTPException:
        # Re-raise HTTPException
        raise
    
    except ValueError as e:
        # Bad request errors (validation, format, dll)
        logger.warning(f"Validation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error_code": "INVALID_INPUT",
                "message": str(e),
                "details": {}
            }
        )
    
    except RuntimeError as e:
        # OCR processing errors
        logger.error(f"OCR processing error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "error_code": "OCR_FAILED",
                "message": str(e),
                "details": {}
            }
        )
    
    except Exception as e:
        # Unexpected errors
        logger.error(f"Unexpected error in OCR endpoint: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "success": False,
                "error_code": "INTERNAL_ERROR",
                "message": "Terjadi kesalahan internal server",
                "details": {"error": str(e)}
            }
        )


@router.get(
    "/ocr/health",
    summary="OCR Health Check",
    description="Check apakah OCR service berjalan dengan baik"
)
async def ocr_health_check():
    """
    Health check endpoint untuk OCR service
    
    Returns:
        Status OCR service
    """
    try:
        # Cek apakah tesseract tersedia
        import pytesseract
        version = pytesseract.get_tesseract_version()
        
        return {
            "status": "healthy",
            "service": "OCR",
            "engine": "pytesseract",
            "tesseract_version": str(version),
            "supported_languages": ["ind", "eng"],
            "max_file_size_mb": MAX_FILE_SIZE / 1024 / 1024
        }
    except Exception as e:
        logger.error(f"OCR health check failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "status": "unhealthy",
                "service": "OCR",
                "error": str(e)
            }
        )

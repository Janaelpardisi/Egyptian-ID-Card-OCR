import os
import uuid
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from ocr_pipeline import detect_and_process_id_card

# ── App setup ───────────────────────────────────────────────────────────────
app = FastAPI(
    title="Egyptian ID Card OCR API",
    description="Extracts structured information from Egyptian National ID card images using YOLO + EasyOCR.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Static files ─────────────────────────────────────────────────────────────
STATIC_DIR = Path(__file__).parent / "static"
STATIC_DIR.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# Temp dir for uploaded images
TEMP_DIR = Path(__file__).parent / "temp"
TEMP_DIR.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".tif", ".webp", ".dng"}


# ── Routes ───────────────────────────────────────────────────────────────────
@app.get("/", include_in_schema=False)
async def serve_index():
    """Serve the main frontend page."""
    index_path = STATIC_DIR / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="Frontend not found.")
    return FileResponse(str(index_path))


@app.post("/api/extract", summary="Extract data from Egyptian ID card image")
async def extract_id_data(file: UploadFile = File(...)):
    """
    Upload an Egyptian ID card image and receive extracted structured data.

    Returns:
    - **first_name**: First name extracted from the card
    - **second_name**: Second / last name extracted
    - **full_name**: Full name (first + second)
    - **national_id**: 14-digit national ID number
    - **address**: Home address
    - **birth_date**: Date of birth decoded from the ID
    - **governorate**: Governorate decoded from the ID
    - **gender**: Gender decoded from the ID
    """
    # Validate extension
    suffix = Path(file.filename).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{suffix}'. Allowed: {', '.join(ALLOWED_EXTENSIONS)}",
        )

    # Save to temp file
    temp_path = TEMP_DIR / f"{uuid.uuid4().hex}{suffix}"
    try:
        content = await file.read()
        temp_path.write_bytes(content)

        # Run OCR pipeline
        first_name, second_name, full_name, national_id, address, birth_date, governorate, gender = (
            detect_and_process_id_card(str(temp_path))
        )

        return JSONResponse(
            content={
                "success": True,
                "data": {
                    "first_name": first_name,
                    "second_name": second_name,
                    "full_name": full_name,
                    "national_id": national_id,
                    "address": address,
                    "birth_date": birth_date,
                    "governorate": governorate,
                    "gender": gender,
                },
            }
        )

    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Processing error: {str(exc)}")

    finally:
        if temp_path.exists():
            temp_path.unlink()


@app.get("/api/health", summary="Health check")
async def health_check():
    return {"status": "ok", "service": "Egyptian ID OCR API"}

# from fastapi import APIRouter, UploadFile, File, HTTPException
# import os
# import shutil

# router = APIRouter()

# UPLOAD_FOLDER = "uploads"

# os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ALLOWED_TYPES = [
#     "image/jpeg",
#     "image/png"
# ]


# @router.post("/analyze")
# async def analyze_rooftop(file: UploadFile = File(...)):

#     # Check file type
#     if file.content_type not in ALLOWED_TYPES:
#         raise HTTPException(
#             status_code=400,
#             detail="Only JPG and PNG images are allowed"
#         )

#     # Create file path
#     file_path = os.path.join(
#         UPLOAD_FOLDER,
#         file.filename
#     )

#     # Save uploaded file
#     with open(file_path, "wb") as buffer:
#         shutil.copyfileobj(file.file, buffer)

#     return {
#         "message": "Image uploaded successfully",
#         "filename": file.filename
#     }
# # What we're doing here
# # When a user uploads:
# # rooftop.jpg

# # the backend will:
# # Image
# #   ↓
# # FastAPI
# #   ↓
# # Check if JPG/PNG
# #   ↓
# # Save image
# #   ↓
# # Return success message

from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
from uuid import uuid4

from app.services.image_analysis import preprocess_image

router = APIRouter()

# Absolute upload directory
BASE_DIR = Path(__file__).resolve().parents[2]
UPLOAD_FOLDER = BASE_DIR / "uploads"
PROCESSED_FOLDER = UPLOAD_FOLDER / "processed"

UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
PROCESSED_FOLDER.mkdir(parents=True, exist_ok=True)

ALLOWED_TYPES = ["image/jpeg", "image/png"]
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@router.post("/analyze")
async def analyze_rooftop(file: UploadFile = File(...)):

    # 1. Validate file type
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Only JPG and PNG images are allowed."
        )

    # 2. Read uploaded image
    image_bytes = await file.read()

    if not image_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded image is empty."
        )

    if len(image_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Image size must not exceed 10 MB."
        )

    # 3. Generate unique filename
    image_id = uuid4().hex

    extension = ".png" if file.content_type == "image/png" else ".jpg"
    original_path = UPLOAD_FOLDER / f"{image_id}{extension}"

    try:
        # 4. Save original image
        original_path.write_bytes(image_bytes)

        # 5. Process image
        result = preprocess_image(
            image_bytes=image_bytes,
            output_dir=PROCESSED_FOLDER,
            image_id=image_id
        )

    except ValueError as error:
        original_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        original_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail="Image processing failed."
        )

    finally:
        await file.close()

    return {
        "message": "Image uploaded and preprocessed successfully.",
        "image_id": image_id,
        "original_image": original_path.name,
        "processing_results": result
    }

from fastapi import APIRouter, UploadFile, File,Request,Form,HTTPException
from src.core.config import settings
import uuid
import os
from src.domain.plate_detector.services import (
    detect_plate_service
)

router = APIRouter(tags=["website"])


@router.post("/detect-plate")
async def detect_plate(
    request:Request,
    image: UploadFile | None = File(default=None),
    use_default: bool | None = Form(default=None),
):  
    if use_default:
        image_path = settings.PLATE_DETECTOR_IMAGE_PATH / "image.png"
    else:
        if image is None:
            raise HTTPException(
                status_code=400,
                detail="No image uploaded"
            )
        filename = (f"{uuid.uuid4()}_{image.filename}")
        image_path = (
            settings.PLATE_DETECTOR_IMAGE_PATH
            / "temp"
            / filename
        )

        # ===== CREATE DIRECTORY =====

        image_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # ===== SAVE IMAGE =====

        contents = await image.read()

        with open(image_path, "wb") as f:
            f.write(contents)
        
    plate_detector = request.app.state.models["plate_detector"]
    plate_ocr = request.app.state.models["plate_ocr"]  
    result = await detect_plate_service(image_path,plate_detector,plate_ocr)

    return result


from fastapi import APIRouter, UploadFile, File,Request,Form,HTTPException
from src.core.config import settings
import uuid
import os
from src.domain.plate_detector.services import (
    detect_plate_service
)
from src.domain.car_detector.car_detector_service import  detect_cars_website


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


@router.post("/detect-car")
async def detect_car(
    request: Request,

    image: UploadFile | None = File(default=None),

    use_default: bool | None = Form(default=None),
):

    try:

        # =================================================
        # DEFAULT IMAGE
        # =================================================

        if use_default:

            image_path = (
                settings.Cars_COUNT_PATH
                / "Mall of Tanta.jpg"
            )

        # =================================================
        # UPLOADED IMAGE
        # =================================================

        else:

            if image is None:

                raise HTTPException(
                    status_code=400,
                    detail="No image uploaded"
                )

            filename = (
                f"{uuid.uuid4()}_{image.filename}"
            )

            image_path = (
                settings.PLATE_DETECTOR_IMAGE_PATH
                / "temp"
                / filename
            )

            # =============================================
            # CREATE DIRECTORY
            # =============================================

            image_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            # =============================================
            # SAVE IMAGE
            # =============================================

            contents = await image.read()

            with open(image_path, "wb") as f:
                f.write(contents)

        # =================================================
        # LOAD MODEL
        # =================================================

        model = request.app.state.models[
            "car_detector"
        ]

        # =================================================
        # RUN DETECTION
        # =================================================

        result = detect_cars_website(
            model=model,
            image_path=image_path
        )

        # =================================================
        # SUCCESS RESPONSE
        # =================================================

        return {

            "success": True,

            "data": result.model_dump()
        }

    # =====================================================
    # PASS THROUGH HTTP ERRORS
    # =====================================================

    except HTTPException:
        raise

    # =====================================================
    # UNEXPECTED ERRORS
    # =====================================================

    except Exception as e:

        return {

            "success": False,

            "error": str(e)
        }

# @router.post("/detect-car")
# async def detect_car(
#     request:Request,
#     image: UploadFile | None = File(default=None),
#     use_default: bool | None = Form(default=None),
# ):  
#     if use_default:
#         image_path = settings.PLATE_DETECTOR_IMAGE_PATH / "image.png"
#     else:
#         if image is None:
#             raise HTTPException(
#                 status_code=400,
#                 detail="No image uploaded"
#             )
#         filename = (f"{uuid.uuid4()}_{image.filename}")
#         image_path = (
#             settings.PLATE_DETECTOR_IMAGE_PATH
#             / "temp"
#             / filename
#         )

#         # ===== CREATE DIRECTORY =====

#         image_path.parent.mkdir(
#             parents=True,
#             exist_ok=True
#         )

#         # ===== SAVE IMAGE =====

#         contents = await image.read()

#         with open(image_path, "wb") as f:
#             f.write(contents)
        
#     model = request.app.state.models["car_detector"]  
#     result =  detect_cars_website(model,image_path)

#     return result


from fastapi import (
    APIRouter,
    Request, 
    HTTPException, 
    UploadFile, 
    File
    )
from src.domain.car_detector.schema import (
    DetectionResponse,
    DetectionRequest,
    GarageDetectionResponse,
    )
from src.domain.park_avail.schema import (
    GarageAvailRequest,
    categorical_features,
    GarageAvailResponse,
    )
import pandas as pd
from pathlib import Path
import shutil
import uuid
import tempfile
import os
from src.domain.car_detector.car_detector_service import detect_cars
from src.domain.plate_detector.schemas import ImageResponse
from src.domain.plate_detector.services import run_plate_detect_from_image
import random
from src.core.config import settings
import asyncio



router = APIRouter(prefix="/ai/v1/cars", tags=["Cars"])


@router.post("/detect/path", response_model=DetectionResponse)
def detect_cars_from_path(request: Request, data: DetectionRequest|None = None):
    """Detect vehicles from a server-side file path."""
    if data is None :
        folder = Path(settings.Cars_COUNT_PATH)
        files = [f for f in folder.iterdir() if f.is_file()]
        image_path = random.choice(files)
        
        data = DetectionRequest(
            image_path=str(image_path),
            conf_threshold=0.45
            )
    try:
        return detect_cars(request.app.state.models["car_detector"], data.image_path, data.conf_threshold)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/detect/upload", response_model=DetectionResponse)
async def detect_cars_from_upload(
    request: Request,
    file: UploadFile = File(...),
    conf_threshold: float = 0.45,
):
    """Detect vehicles from an uploaded image file."""
    tmp_path = Path(f"/tmp/{uuid.uuid4()}_{file.filename}")
    try:
        with tmp_path.open("wb") as f:
            shutil.copyfileobj(file.file, f)
        return detect_cars(request.app.state.models["car_detector"], str(tmp_path), conf_threshold)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        tmp_path.unlink(missing_ok=True)

@router.post(
    "/garages/freespace",
    response_model=list[GarageDetectionResponse],
)
async def count_cars_for_garages(
    request: Request,
    garage_names: list[str],
):
    try:
        folder = Path(settings.Cars_COUNT_PATH)

        files = [f for f in folder.iterdir() if f.is_file()]

        if not files:
            raise HTTPException(
                status_code=500,
                detail="No images found in Cars_COUNT_PATH",
            )

        results = []

        for garage_name in garage_names:
            try:
                # try to find image with same garage name
                matching_files = list(folder.glob(f"{garage_name}.*"))

                if matching_files:
                    image_path = matching_files[0]
                else:
                    # fallback random image
                    image_path = random.choice(files)

                detection_result = detect_cars(
                    request.app.state.models["car_detector"],
                    str(image_path),
                    0.45,
                )

                results.append(
                    GarageDetectionResponse(
                        garage_name=garage_name,
                        result=detection_result,
                    )
                )

            except Exception as e:
                results.append(
                    GarageDetectionResponse(
                        garage_name=garage_name,
                        error=str(e),
                    )
                )

        return results

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))    
    
    
# @router.post("/garages/freespace",response_model=list[GarageAvailResponse])
# async def predict_occupancy(request: Request, data: list[GarageAvailRequest]):
#     model = request.app.state.models["avail_predictor"]
#     encoder = request.app.state.encoders["avail_encoder"]
#     responses:list[GarageAvailResponse] = []
#     for item in data:
#         input_df = pd.DataFrame([{
#             "ParkingLocation": item.ParkingLocation,
#             "Capacity": item.Capacity,
#             "TrafficConditionNearby": item.TrafficConditionNearby,
#             "QueueLength": item.QueueLength,
#             "IsSpecialDay": item.IsSpecialDay,
#             "Hour": item.Hour,
#             "DayOfWeek": item.DayOfWeek,
#             "IsWeekend": item.IsWeekend
#         }])

#         input_df[categorical_features] = encoder.transform(input_df[categorical_features])
#         prediction = model.predict(input_df)[0]
#         responses.append(GarageAvailResponse(
#             ParkingLocation=item.ParkingLocation,
#             occupancy_level=round(float(prediction),2)
#             ))

#     return responses

@router.post("/availability/",response_model=None)
async def predict_availability(request: Request, data:GarageAvailRequest):
    model = request.app.state.models["avail_predictor"]
    encoder = request.app.state.encoders["avail_encoder"]
    input_df = pd.DataFrame([{
        "ParkingLocation": data.ParkingLocation,
        "Capacity": data.Capacity,
        "TrafficConditionNearby": data.TrafficConditionNearby,
        "QueueLength": data.QueueLength,
        "IsSpecialDay": data.IsSpecialDay,
        "Hour": data.Hour,
        "DayOfWeek": data.DayOfWeek,
        "IsWeekend": data.IsWeekend
    }])

    input_df[categorical_features] = encoder.transform(input_df[categorical_features])
    prediction = model.predict(input_df)[0]

    return GarageAvailResponse(
            ParkingLocation=data.ParkingLocation,
            availability=(100 - round(float(prediction),2))
            )   

@router.post("/plate/detect", response_model=ImageResponse)
async def detect_image(request:Request,file: UploadFile = File(...)):
    """Receives a car image, detects the license plate,
       and returns the Arabic plate text and confidence score."""

    # Save uploaded file to a temp path
    tmp_path = None
    try:
        ext = os.path.splitext(file.filename)[-1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
            shutil.copyfileobj(file.file, tmp)
            tmp_path = tmp.name

        # Run image pipeline
        plate_text, confidence = run_plate_detect_from_image(
            request.app.state.models["plate_detector"],
            request.app.state.models["plate_ocr"],
            tmp_path
            )

        # Handle no detection
        if plate_text is None:
            raise HTTPException(
                status_code = 404,
                detail = "No license plate detected in the image."
            )

        return ImageResponse(
            english_text=  plate_text[0],
            arabic_text= plate_text[1],
            confidence = round(confidence, 2)
        )

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.unlink(tmp_path)
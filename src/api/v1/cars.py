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
    )
from src.domain.park_avail.schema import (
    GarageAvailRequest,
    categorical_features,
    GarageAvailResponse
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



router = APIRouter(prefix="/ai/v1/cars", tags=["Cars"])


@router.post("/detect/path", response_model=DetectionResponse)
def detect_cars_from_path(request: Request, data: DetectionRequest):
    """Detect vehicles from a server-side file path."""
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


@router.post("/availability/predict",response_model=GarageAvailResponse)
async def predict_occupancy(request: Request, data: GarageAvailRequest):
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

    return GarageAvailResponse(occupancy_level=round(float(prediction),2))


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
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
import pandas as pd
from pathlib import Path
import shutil
import uuid
from fastapi import Request
from domain.car_detector.schema import DetectionResponse, DetectionRequest
from domain.car_detector.car_detector_service import detect_cars
from domain.park_avail.schema import GarageAvailRequest, categorical_features, GarageAvailResponse

router = APIRouter(prefix="/ai/v1", tags=["Cars"])

@router.post("/cars/detect/path", response_model=DetectionResponse)
def detect_from_path(request: Request, data: DetectionRequest):
    """Detect vehicles from a server-side file path."""
    try:
        return detect_cars(request.app.state.models["car_detector"], data.image_path, data.conf_threshold)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/cars/detect/upload", response_model=DetectionResponse)
async def detect_from_upload(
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
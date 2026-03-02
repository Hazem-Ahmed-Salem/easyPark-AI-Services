from core.config import settings
from ultralytics import YOLO

def load_models():
    yolo_model = YOLO(str(settings.YOLO_MODEL_PATH))
    return {
        "car_detector": yolo_model
    }
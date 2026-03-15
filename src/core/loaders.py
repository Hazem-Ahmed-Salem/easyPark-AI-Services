from core.config import settings
from ultralytics import YOLO
import joblib

def load_models():
    yolo_model = YOLO(str(settings.YOLO_MODEL_PATH))
    avail_model = joblib.load(str(settings.AVAIL_MODEL_PATH))
    return {
        "car_detector": yolo_model,
        "avail_predictor": avail_model,
    }

def load_encoders():
    avail_encoder = joblib.load(str(settings.AVAIL_ENCODER_PATH))
    return {
        "avail_encoder": avail_encoder
    }
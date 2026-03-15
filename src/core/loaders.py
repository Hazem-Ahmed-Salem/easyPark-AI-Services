from src.core.config import settings
from ultralytics import YOLO
import joblib
import torch

def load_yolo(path, device):
    model = YOLO(str(path))
    model.to(device)
    # if device == "cuda":
    #     model.half()
    return model

def load_models():
    device = "cuda" if torch.cuda.is_available() else "cpu"
    yolo_model = load_yolo(settings.YOLO_MODEL_PATH,device)
    avail_model = joblib.load(str(settings.AVAIL_MODEL_PATH))
    plate_detector = load_yolo(settings.PLATE_DETECTOR_PATH,device)
    plate_ocr_model = load_yolo(settings.OCR_MODEL_PATH,device)
    return {
        "car_detector": yolo_model,
        "avail_predictor": avail_model,
        "plate_detector": plate_detector,
        "plate_ocr": plate_ocr_model,
    }

def load_encoders():
    avail_encoder = joblib.load(str(settings.AVAIL_ENCODER_PATH))
    return {
        "avail_encoder": avail_encoder
    }
from ultralytics import YOLO
# from ai_models import yolo
# from pathlib import Path
from .schema import DetectionResponse, CLASS_IDS
from src.core.config import settings
# import shutil
# import uuid

def detect_cars(model: YOLO, image_path: str, conf_threshold: float = 0.45) -> DetectionResponse:
    # model = YOLO(str(settings.YOLO_MODEL_PATH))
    results = model(image_path, conf=conf_threshold)[0]

    counter = 0
    for box in results.boxes:
        cls_id = int(box.cls[0])
        if cls_id not in CLASS_IDS:
            continue
        counter+=1

    return DetectionResponse(
        image_path=image_path,
        conf_threshold=conf_threshold,
        car_count=counter,
    )


from ultralytics import YOLO
from pathlib import Path
from schema import DetectionResponse, CLASS_IDS
import shutil
import uuid


def detect_cars(image_path: str, conf_threshold: float = 0.45) -> DetectionResponse:
    model = YOLO("yolov8m.pt")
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
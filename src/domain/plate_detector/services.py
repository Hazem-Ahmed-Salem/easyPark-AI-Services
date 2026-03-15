import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.domain.plate_detector.utils import (
    detect_plate,
    crop_plate,
    recognize_characters,
    map_plate_text,
)


def run_plate_detect_from_image(plate_model, ocr_model, image_path: str):

    # Detect plate
    detections = detect_plate(plate_model, image_path)

    if not detections:
        return None, None

    # Crop plate
    cropped_plates = crop_plate(image_path, detections)

    # Recognize characters
    raw_text = recognize_characters(ocr_model, cropped_plates[0])

    # Map to Arabic
    arabic_text = map_plate_text(raw_text)

    # Get confidence of best detection
    confidence = max(detections, key=lambda d: d["confidence"])["confidence"]

    return (raw_text, arabic_text), confidence
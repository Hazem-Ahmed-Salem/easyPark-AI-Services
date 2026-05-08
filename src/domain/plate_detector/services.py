import sys
import os
import base64
from src.core.config import settings
import cv2
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.domain.plate_detector.utils import (
    detect_plate,
    crop_plate,
    recognize_characters,
    map_plate_text,
    draw_detections,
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






async def detect_plate_service(
    image_path,
    plate_model,
    ocr_model
):

    # ===== ORIGINAL IMAGE =====

    original = cv2.imread(str(image_path))

    if original is None:
        return {
            "success": False,
            "error": "Failed to read image"
        }

    # ===== DETECTION =====

    detections = detect_plate(
        plate_model,
        image_path
    )

    if not detections:
        return {
            "success": False,
            "error": "No plate detected"
        }

    # ===== CROP =====

    cropped_plates = crop_plate(
        image_path,
        detections
    )

    # ===== OCR =====

    raw_text = recognize_characters(
        ocr_model,
        cropped_plates[0]
    )

    arabic_text = map_plate_text(raw_text)

    # ===== CONFIDENCE =====

    confidence = max(
        detections,
        key=lambda d: d["confidence"]
    )["confidence"]

    # ===== DRAW DETECTIONS =====

    annotated = draw_detections(
        image_path,
        detections,
        raw_text
    )

    # ===== OPTIONAL RESIZE =====

    max_display = 900

    def resize_if_needed(img):

        h, w = img.shape[:2]

        if max(h, w) > max_display:

            scale = max_display / max(h, w)

            img = cv2.resize(
                img,
                (
                    int(w * scale),
                    int(h * scale)
                )
            )

        return img

    original  = resize_if_needed(original)
    annotated = resize_if_needed(annotated)

    # ===== ENCODE ORIGINAL =====

    ok1, original_buffer = cv2.imencode(
        ".jpg",
        original
    )

    # ===== ENCODE ANNOTATED =====

    ok2, annotated_buffer = cv2.imencode(
        ".jpg",
        annotated
    )

    if not ok1 or not ok2:
        return {
            "success": False,
            "error": "Failed to encode image"
        }

    original_base64 = base64.b64encode(
        original_buffer.tobytes()
    ).decode("utf-8")

    annotated_base64 = base64.b64encode(
        annotated_buffer.tobytes()
    ).decode("utf-8")

    # ===== RESPONSE =====

    return {
        "success": True,

        "data": {
            "plate_text": arabic_text,

            "confidence": float(confidence),

            "original_image_base64":
                original_base64,

            "annotated_image_base64":
                annotated_base64
        }
    }
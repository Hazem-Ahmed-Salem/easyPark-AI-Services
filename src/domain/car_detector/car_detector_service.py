from ultralytics import YOLO
# from ai_models import yolo
# from pathlib import Path
from .schema import DetectionResponse, CLASS_IDS , DetectionWebsiteResponse
from src.core.config import settings
# import shutil
# import uuid
import base64
import cv2
from pathlib import Path



def detect_cars(model: YOLO, image_path, conf_threshold: float = 0.45) -> DetectionResponse:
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




def detect_cars_website(
    model: YOLO,
    image_path,
    conf_threshold: float = 0.45,
) -> DetectionWebsiteResponse:

    image_path = Path(image_path)

    if not image_path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")

    # -------------------------------------------------
    # Run inference
    # -------------------------------------------------
    results = model(str(image_path), conf=conf_threshold)[0]

    # -------------------------------------------------
    # Load image
    # -------------------------------------------------
    original_img = cv2.imread(str(image_path))

    if original_img is None:
        raise ValueError("Failed to load image")

    annotated_img = original_img.copy()

    h, w = annotated_img.shape[:2]

    detections = []

    # -------------------------------------------------
    # Draw detections
    # -------------------------------------------------
    for box in results.boxes:

        cls_id = int(box.cls[0])

        if cls_id not in CLASS_IDS:
            continue

        label = CLASS_IDS[cls_id]

        confidence = float(box.conf[0])

        x1, y1, x2, y2 = map(int, box.xyxy[0])

        detections.append(
            {
                "label": label,
                "confidence": round(confidence, 4),
                "bbox": [x1, y1, x2, y2],
            }
        )

        # ---------------------------------------------
        # Draw rectangle
        # ---------------------------------------------
        color = (0, 200, 255)

        cv2.rectangle(
            annotated_img,
            (x1, y1),
            (x2, y2),
            color,
            2,
        )

        # ---------------------------------------------
        # Label text
        # ---------------------------------------------
        text = f"{label} {confidence:.0%}"

        font_scale = max(0.4, min(w, h) / 1200)

        (tw, th), baseline = cv2.getTextSize(
            text,
            cv2.FONT_HERSHEY_SIMPLEX,
            font_scale,
            1,
        )

        cv2.rectangle(
            annotated_img,
            (x1, y1 - th - baseline - 6),
            (x1 + tw + 6, y1),
            color,
            -1,
        )

        cv2.putText(
            annotated_img,
            text,
            (x1 + 3, y1 - baseline - 3),
            cv2.FONT_HERSHEY_SIMPLEX,
            font_scale,
            (0, 0, 0),
            1,
            cv2.LINE_AA,
        )

    # -------------------------------------------------
    # Counter banner
    # -------------------------------------------------
    car_count = len(detections)

    banner_text = f"Cars detected: {car_count}"

    banner_font_scale = max(0.7, min(w, h) / 800)

    banner_thickness = 2

    (bw, bh), bbaseline = cv2.getTextSize(
        banner_text,
        cv2.FONT_HERSHEY_DUPLEX,
        banner_font_scale,
        banner_thickness,
    )

    pad = 10

    overlay = annotated_img.copy()

    cv2.rectangle(
        overlay,
        (0, 0),
        (bw + pad * 2, bh + bbaseline + pad * 2),
        (20, 20, 20),
        -1,
    )

    cv2.addWeighted(
        overlay,
        0.6,
        annotated_img,
        0.4,
        0,
        annotated_img,
    )

    cv2.putText(
        annotated_img,
        banner_text,
        (pad, bh + pad),
        cv2.FONT_HERSHEY_DUPLEX,
        banner_font_scale,
        (0, 230, 255),
        banner_thickness,
        cv2.LINE_AA,
    )

    # -------------------------------------------------
    # Save annotated image
    # -------------------------------------------------
    output_dir = Path("results")

    output_dir.mkdir(exist_ok=True)

    annotated_path = output_dir / f"detected_{image_path.name}"

    cv2.imwrite(str(annotated_path), annotated_img)

    # -------------------------------------------------
    # Convert original image to base64
    # -------------------------------------------------
    _, original_buffer = cv2.imencode(".jpg", original_img)

    original_base64 = base64.b64encode(
        original_buffer
    ).decode("utf-8")

    # -------------------------------------------------
    # Convert annotated image to base64
    # -------------------------------------------------
    _, annotated_buffer = cv2.imencode(".jpg", annotated_img)

    annotated_base64 = base64.b64encode(
        annotated_buffer
    ).decode("utf-8")

    # -------------------------------------------------
    # Return response
    # -------------------------------------------------
    return DetectionWebsiteResponse(
        image_path=str(image_path),
        annotated_image_path=str(annotated_path),
        conf_threshold=conf_threshold,
        car_count=car_count,
        detections=detections,
        original_image_base64=original_base64,
        annotated_image_base64=annotated_base64,
    )
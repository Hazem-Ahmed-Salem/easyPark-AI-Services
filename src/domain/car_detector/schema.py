from pydantic import BaseModel, Field, field_validator
from pathlib import Path
import base64

CLASS_IDS = {2: "car", 5: "bus", 7: "truck"}


class DetectionRequest(BaseModel):
    image_path: str
    conf_threshold: float = Field(default=0.45, ge=0.0, le=1.0)

    @field_validator("image_path")
    @classmethod
    def path_must_exist(cls, v):
        if not Path(v).exists():
            raise ValueError(f"Image not found: {v}")
        return v

class CarCountRequest(BaseModel):
    name:str


    
class CarCountResponse(BaseModel):
    garage_name:str
    car_count:int

class DetectedObject(BaseModel):
    class_id: int
    label: str
    confidence: float


class DetectionResponse(BaseModel):
    image_path:str
    conf_threshold:float
    car_count: int

class DetectionWebsiteResponse(BaseModel):
    image_path:str
    conf_threshold:float
    car_count: int
    annotated_image_path:str
    detections:list[dict]
    original_image_base64:str
    annotated_image_base64:str
    
class GarageDetectionResponse(BaseModel):
    garage_name: str
    result: DetectionResponse | None = None
    error: str | None = None
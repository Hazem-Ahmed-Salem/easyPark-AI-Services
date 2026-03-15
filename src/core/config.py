"""Application configuration via pydantic-settings."""

from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from functools import lru_cache


class Settings(BaseSettings):
    """Central configuration loaded from environment / .env file."""
    YOLO_MODEL_PATH: Path = Path(__file__).resolve().parents[2] / "ai_models" / "yolov8m.pt"
    AVAIL_MODEL_PATH: Path = Path(__file__).resolve().parents[2] / "ai_models" / "parking_availability.joblib"
    AVAIL_ENCODER_PATH: Path = Path(__file__).resolve().parents[2] / "ai_models" / "encoder.joblib"
    PLATE_DETECTOR_PATH: Path = Path(__file__).resolve().parents[2] / "ai_models" / "plate_detector.pt"
    OCR_MODEL_PATH:Path = Path(__file__).resolve().parents[2] / "ai_models" / "char_recognizer.pt"

    PLATE_MAP:dict = {
    "alif" : "ا",
    "baa" : "ب",
    "taa" : "ت",
    "thaa" : "ث",
    "jeem" : "ج",
    "haa" : "ح",
    "khaa" : "خ",
    "daal" : "د",
    "zaal" : "ذ",
    "raa" : "ر",
    "zay" : "ز",
    "seen" : "س",
    "sheen" : "ش",
    "saad" : "ص",
    "daad" : "ض",
    "Taa" : "ط",
    "Thaa" : "ظ",
    "ain" : "ع",
    "ghayn" : "غ",
    "faa" : "ف",
    "qaaf" : "ق",
    "kaaf" : "ك",
    "laam" : "ل",
    "meem" : "م",
    "noon" : "ن",
    "waw" : "و",
    "yaa" : "ي",
    "7aa" : "ة",
    "0" : "٠",
    "1" : "١",
    "2" : "٢",
    "3" : "٣",
    "4" : "٤",
    "5" : "٥",
    "6" : "٦",
    "7" : "٧",
    "8" : "٨",
    "9" : "٩",
}
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )
    
    
@lru_cache
def get_settings():
    return Settings()

settings = get_settings()  

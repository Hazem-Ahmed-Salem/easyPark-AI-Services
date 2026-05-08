"""Application configuration via pydantic-settings."""

from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from functools import lru_cache

import torch


class Settings(BaseSettings):
    """Central configuration loaded from environment / .env file."""
    YOLO_MODEL_PATH: Path = Path(__file__).resolve().parents[2] / "ai_models" / "yolov8m.pt"
    AVAIL_MODEL_PATH: Path = Path(__file__).resolve().parents[2] / "ai_models" / "parking_availability.joblib"
    AVAIL_ENCODER_PATH: Path = Path(__file__).resolve().parents[2] / "ai_models" / "encoder.joblib"
    PLATE_DETECTOR_PATH: Path = Path(__file__).resolve().parents[2] / "ai_models" / "plate_detector.pt"
    OCR_MODEL_PATH:Path = Path(__file__).resolve().parents[2] / "ai_models" / "char_recognizer.pt"
    Cars_COUNT_PATH: Path = Path(__file__).resolve().parents[2] / "assets" / "cars_count"
    PLATE_DETECTOR_IMAGE_PATH: Path = Path(__file__).resolve().parents[2] / "assets" / "plate_detector"
    
    # Chatbot model and adapter paths
    CLASSIFIER_MODEL_PATH: Path = Path(__file__).resolve().parents[2] / "ai_models" / "qwen-0.5b"
    GENERATOR_MODEL_PATH: Path = Path(__file__).resolve().parents[2] / "ai_models" / "qwen-0.5b"
    CLASSIFIER_ADAPTER_PATH: Path = Path(__file__).resolve().parents[2] / "adapters" / "qwen_classifier_0.5b_adapter"
    GENERATOR_ADAPTER_PATH: Path = Path(__file__).resolve().parents[2] / "adapters" / "qwen_generation_0.5b_adapter"
    DEVICE: str = "cuda" if torch.cuda.is_available() else "cpu"
    VALID_INTENTS: list[str] = [
    "Book_Session",
    "Search_Parking_Area",
    "Check_Parking_Details",
    "View_Session_History",
    "View_Current_Session",
    "Cancel_Session",
    "Update_Profile",
    "Add_Car",
    "Delete_Car",
    "Reset_Password",
    "Add_Card",
    "Delete_Card",
    "App_Info"
    ]

    CLASSIFIER_SYSTEM_PROMPT: str = (
        "You are an intent classifier for easyPark, a smart parking reservation app. "
        "Given the user message, respond with only the intent label, nothing else. "
        "Intents: Book_Session, Search_Parking_Area, Check_Parking_Details, "
        "View_Session_History, View_Current_Session, Cancel_Session, Update_Profile, "
        "Add_Car, Delete_Car, Reset_Password, Add_Card, Delete_Card, App_Info"
    )

    GENERATOR_SYSTEM_PROMPT: str = (
        "You are a helpful assistant for easyPark, a smart parking reservation app. "
        "You will be given the user's message and the detected intent. "
        "Generate a helpful, natural, and concise response based on both."
    )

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

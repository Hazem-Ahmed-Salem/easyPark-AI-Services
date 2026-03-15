"""Application configuration via pydantic-settings."""

from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path


class Settings(BaseSettings):
    """Central configuration loaded from environment / .env file."""
    YOLO_MODEL_PATH: Path = Path(__file__).resolve().parents[1] / "ai_models" / "yolov8m.pt"
    AVAIL_MODEL_PATH: Path = Path(__file__).resolve().parents[1] / "ai_models" / "parking_availability.joblib"
    AVAIL_ENCODER_PATH: Path = Path(__file__).resolve().parents[1] / "ai_models" / "encoder.joblib"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )
    


settings = Settings()

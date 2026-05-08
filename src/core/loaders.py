import asyncio
from src.core.config import settings
from ultralytics import YOLO
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel
import joblib
import torch


def load_yolo(path, device):
    model = YOLO(str(path))
    model.to(device)
    return model


async def load_models():
    device = "cuda" if torch.cuda.is_available() else "cpu"
    loop = asyncio.get_event_loop()

    # ---------------- YOLO ----------------
    def _load_yolo_car():
        return load_yolo(settings.YOLO_MODEL_PATH, device)

    def _load_plate_detector():
        return load_yolo(settings.PLATE_DETECTOR_PATH, device)

    def _load_plate_ocr():
        return load_yolo(settings.OCR_MODEL_PATH, device)

    # ---------------- Classical ML ----------------
    def _load_avail():
        return joblib.load(str(settings.AVAIL_MODEL_PATH))

    # ---------------- CLASSIFIER ----------------
    def _load_classifier():
        tokenizer = AutoTokenizer.from_pretrained(
            settings.CLASSIFIER_MODEL_PATH,
            local_files_only=True
        )

        base_model = AutoModelForCausalLM.from_pretrained(
            settings.CLASSIFIER_MODEL_PATH,
            torch_dtype=torch.float16,
            device_map=None,
            low_cpu_mem_usage=False
        )

        # ensure weights are consistent
        base_model.tie_weights()

        model = PeftModel.from_pretrained(
            base_model,
            settings.CLASSIFIER_ADAPTER_PATH
        )

        # 🔥 critical fix
        model = model.merge_and_unload()

        # re-tie after merge (fix warning)
        model.tie_weights()

        model.to(device)
        model.eval()

        return tokenizer, model

    # ---------------- GENERATOR ----------------
    def _load_generator():
        tokenizer = AutoTokenizer.from_pretrained(
            settings.GENERATOR_MODEL_PATH,
            local_files_only=True
        )

        base_model = AutoModelForCausalLM.from_pretrained(
            settings.GENERATOR_MODEL_PATH,
            torch_dtype=torch.float16,
            device_map=None,
            low_cpu_mem_usage=False
        )

        base_model.tie_weights()

        model = PeftModel.from_pretrained(
            base_model,
            settings.GENERATOR_ADAPTER_PATH
        )

        # 🔥 critical fix
        model = model.merge_and_unload()

        model.tie_weights()

        model.to(device)
        model.eval()

        return tokenizer, model

    # ================= SEQUENTIAL LOAD (IMPORTANT) =================
    yolo_model = await loop.run_in_executor(None, _load_yolo_car)
    avail_model = await loop.run_in_executor(None, _load_avail)
    plate_detector = await loop.run_in_executor(None, _load_plate_detector)
    plate_ocr_model = await loop.run_in_executor(None, _load_plate_ocr)

    chat_classifier_tokenizer, chat_classifier_model = await loop.run_in_executor(
        None, _load_classifier
    )

    chat_generator_tokenizer, chat_generator_model = await loop.run_in_executor(
        None, _load_generator
    )

    return {
        "car_detector": yolo_model,
        "avail_predictor": avail_model,
        "plate_detector": plate_detector,
        "plate_ocr": plate_ocr_model,
        "chat_classifier_tokenizer": chat_classifier_tokenizer,
        "chat_classifier_model": chat_classifier_model,
        "chat_generator_tokenizer": chat_generator_tokenizer,
        "chat_generator_model": chat_generator_model,
    }

def load_encoders():
    avail_encoder = joblib.load(str(settings.AVAIL_ENCODER_PATH))
    return {
        "avail_encoder": avail_encoder
    }
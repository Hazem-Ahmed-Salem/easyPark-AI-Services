import torch
from src.domain.chatbot.utils import generate_system_prompt
from src.core.config import settings
from google import genai
from google.genai import types
import time
from typing import Tuple, Optional

def classify_intent(user_input: str,classifier_tokenizer,classifier_model) -> tuple[str, float]:
    messages = [
        {"role": "system", "content": settings.CLASSIFIER_SYSTEM_PROMPT},
        {"role": "user", "content": user_input}
    ]

    text = classifier_tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True
    )

    inputs = classifier_tokenizer([text], return_tensors="pt").to("cuda")
    

    with torch.inference_mode():
        outputs = classifier_model.generate(
            **inputs,
            max_new_tokens=10,
            do_sample=False,
            return_dict_in_generate=True,
            output_scores=True
        )

    # Get confidence from first generated token
    first_token_scores = outputs.scores[0][0]
    probabilities = torch.softmax(first_token_scores, dim=-1)
    confidence = round(float(probabilities.max().item()), 6)


    intent = classifier_tokenizer.decode(
        outputs.sequences[0][len(inputs.input_ids[0]):],
        skip_special_tokens=True
    ).strip()

    if intent not in settings.VALID_INTENTS:
        intent = "App_Info"
        confidence = 0.0

    return intent, confidence


def generate_response(intent: str, user_input: str,generator_tokenizer,generator_model) -> str:
    messages = [
        {"role": "system", "content": settings.GENERATOR_SYSTEM_PROMPT},
        {"role": "user", "content": f"Intent: {intent}\nUser: {user_input}"}
    ]

    text = generator_tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True
    )

    inputs = generator_tokenizer([text], return_tensors="pt").to("cuda")

    with torch.inference_mode():
        outputs = generator_model.generate(
            **inputs,
            max_new_tokens=100,
            temperature=0.7,
            top_p=0.9,
            do_sample=True
        )

    response = generator_tokenizer.decode(
        outputs[0][len(inputs.input_ids[0]):],
        skip_special_tokens=True
    )

    return response


def clean_message_gemini(message: str, parking_list: list[str])-> dict :
    api_key="AIzaSyDhnk6i7W3Rt6l-Jyw4zGdIbcbQFVBIx9I"
    client = genai.Client(api_key=api_key)
    
    system_prompt = generate_system_prompt(parking_list)
    
    config = types.GenerateContentConfig(
        system_instruction=system_prompt,
        thinking_config=types.ThinkingConfig(
            thinking_level=types.ThinkingLevel.MINIMAL,
            include_thoughts=False),
        temperature=0.7,  # Lower = more focused/factual; Higher = more creative (0.0 to 2.0)
        max_output_tokens=150
    )
    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-3.1-flash-lite-preview",
                contents=f"user's message: {message}",
                config=config
            )

            text = (response.text or "").strip()

            if not text:
                raise ValueError("Empty response from Gemini")

            return {
                "success": True,
                "message": text
            }

        except Exception as e:
            print(f"[Gemini Attempt {attempt+1}] Error: {e}")
            time.sleep(1)

    return {
        "success": False,
        "error": "Gemini service unavailable"
    }

# ✅ Safer classifier
def intent_classifier(message: str) -> Tuple[bool, str, Optional[str]]:
    normalized = message.strip().lower()

    if normalized.startswith("no_topic_flag"):
        clean = message[len("no_topic_flag"):].strip()
        return True, clean, "no_topic_flag"

    elif normalized.startswith("no_parking_flag"):
        clean = message[len("no_parking_flag"):].strip()
        return True, clean, "no_parking_flag"

    return False, message, None

# ✅ Main entry (safe + resilient)
def clean_user_message(message: str, parking_list: list[str]) -> Tuple[bool, str, str]:
    result = clean_message_gemini(message, parking_list)

    # 🔴 AI failed → graceful fallback
    if not result["success"]:
        return True, "AI service is currently busy. Please try again.", "error_intent"

    cleaned_message = result["message"]

    flag, final_message, intent = intent_classifier(cleaned_message)

    return flag, final_message, intent or ""
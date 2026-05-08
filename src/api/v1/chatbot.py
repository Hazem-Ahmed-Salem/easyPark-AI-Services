from fastapi import (
    APIRouter,
    Request, 
    HTTPException, 
    UploadFile, 
    File
    )
from src.domain.chatbot.schemas import ChatbotRequest, ChatbotResponse
from src.domain.chatbot.services import classify_intent, clean_user_message, generate_response

router = APIRouter(prefix="/ai/v1/chat", tags=["Chatbot"])


@router.post("/message")
async def process_message(request: Request, message: ChatbotRequest) -> ChatbotResponse:
    flag, cleaned_message, out_intent = clean_user_message(
        message.user_input,
        message.parking_list
    )
     # 🔴 AI failed
    if flag and out_intent == "error_intent":
        return ChatbotResponse(
            intent="error",
            response="AI service is currently busy. Please try again."
        )

    # 🟡 validation flags
    if flag and out_intent in ["no_topic_flag", "no_parking_flag"]:
        return ChatbotResponse(
            intent=out_intent,
            response=cleaned_message
        )
    
    classifier_tokenizer = request.app.state.models["chat_classifier_tokenizer"]
    classifier_model = request.app.state.models["chat_classifier_model"]
    generator_tokenizer = request.app.state.models["chat_generator_tokenizer"]
    generator_model = request.app.state.models["chat_generator_model"]

    intent, confidence = classify_intent(
        user_input=cleaned_message,
        classifier_tokenizer=classifier_tokenizer,
        classifier_model=classifier_model
    )

    if confidence < 0.50:
        intent = "Not_App_Info"
        response = "Apologies, but I can only assist with topics that fall within the scope of this application."
        return ChatbotResponse(intent=intent, response=response)
    
    response = generate_response(
        intent=intent,
        user_input=cleaned_message,
        generator_tokenizer=generator_tokenizer,
        generator_model=generator_model
    )

    return ChatbotResponse(intent=intent, response=response)
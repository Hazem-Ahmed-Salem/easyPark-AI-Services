from pydantic import BaseModel, Field


class ChatbotRequest(BaseModel):
    user_input: str 
    parking_list: list[str]  
    
class ChatbotResponse(BaseModel):
    intent: str = Field(..., description="The detected intent of the user's message")
    response: str = Field(..., description="The chatbot's generated response to the user")
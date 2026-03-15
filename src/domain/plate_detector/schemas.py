from pydantic import BaseModel


class ImageResponse(BaseModel):

    english_text : str
    arabic_text: str
    confidence : float
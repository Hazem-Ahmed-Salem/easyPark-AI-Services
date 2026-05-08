import logging
from src.core.lifespan import lifespan
from src.api.v1.cars import router as cars_router
from src.api.v1.chatbot import router as chatbot_router
from src.api.v1.website import router as website_router

from fastapi import FastAPI,Request
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(
    title="EasyPark AI Service",
    version="0.1.0",
    description="AI services for EasyPark",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(cars_router)
app.include_router(chatbot_router)
app.include_router(website_router)


@app.get("/health", tags=["Health"])
async def health_check():
    """Simple health check endpoint."""
    return {"status": "ok"}

@app.get("/gpu", tags=["GPU Check"])
async def gpu_check(request:Request):
    """Simple health check endpoint."""
    import torch
    print(torch.cuda.is_available())
    print(torch.cuda.get_device_name(0))
    model = request.app.state.models["car_detector"]
    try:
        IS_GPU_WORKING = True
        model.to("cuda")
    except:
        IS_GPU_WORKING = False
    return {
            "Yolo Test":IS_GPU_WORKING,
            "torch.cuda.is_available()": torch.cuda.is_available(),
            "torch.cuda.get_device_name(0)":torch.cuda.get_device_name(0)}
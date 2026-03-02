import logging
from contextlib import asynccontextmanager
from api.v1.cars import router as cars_router
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup / shutdown lifecycle."""

    # Before yield, do things before the server starts
    yield
    # After yield, do things after the server stops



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


@app.get("/health", tags=["Health"])
async def health_check():
    """Simple health check endpoint."""
    return {"status": "ok"}
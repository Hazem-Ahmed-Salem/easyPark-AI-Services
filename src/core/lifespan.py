from contextlib import asynccontextmanager
from fastapi import FastAPI
from core.model_loader import load_models


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup / shutdown lifecycle."""
    app.state.models = load_models()
    # Before yield, do things before the server starts
    yield
    # After yield, do things after the server stops

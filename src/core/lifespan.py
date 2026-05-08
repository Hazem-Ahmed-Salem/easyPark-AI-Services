from contextlib import asynccontextmanager
from fastapi import FastAPI
from src.core.loaders import load_models, load_encoders


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup / shutdown lifecycle."""
    app.state.models = await load_models()
    app.state.encoders = load_encoders()
    # Before yield, do things before the server starts
    yield
    # After yield, do things after the server stops

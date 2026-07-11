import asyncio
import logging
import os

from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware

from app.routers.detect import router as detect_router
from app.schemas import HealthResponse
from app.services.model_loader import load_models, models_loaded

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="AI Text Detection API", version="1.0.0")

cors_origins = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:3000,http://127.0.0.1:3000",
).split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in cors_origins if origin.strip()],
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1|192\.168\.\d{1,3}\.\d{1,3})(:\d+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(detect_router)


@app.on_event("startup")
async def startup_event() -> None:
    app.state.models_ready = False
    logger.info("Loading ML models (this may take a minute on first run)...")

    loop = asyncio.get_event_loop()
    await loop.run_in_executor(None, load_models)

    app.state.models_ready = True
    logger.info("Models loaded and ready.")


@app.get("/health", response_model=HealthResponse)
async def health(response: Response) -> HealthResponse:
    ready = models_loaded()
    if not ready:
        response.status_code = 503
    return HealthResponse(
        status="ok" if ready else "loading",
        models_loaded=ready,
    )

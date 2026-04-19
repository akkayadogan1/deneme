from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.routers import health, instagram
from app.utils.logger import configure_logging, get_logger

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    logger = get_logger("startup")
    logger.info(
        "server_starting",
        salon=settings.SALON_NAME,
        environment=settings.ENVIRONMENT,
        model=settings.CLAUDE_MODEL,
    )
    yield
    logger.info("server_stopping")


app = FastAPI(
    title=f"{settings.SALON_NAME} — Automation Platform",
    description="Instagram DM + Claude AI + Telegram Notification System",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs" if settings.ENVIRONMENT != "production" else None,
    redoc_url=None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://www.facebook.com", "https://graph.facebook.com"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(instagram.router)

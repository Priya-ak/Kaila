from __future__ import annotations

import logging
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.health import router as health_router
from app.core.config import settings
from app.core.logging import setup_logging
from app.core.middleware import (
    RequestIDMiddleware,
    SecurityHeadersMiddleware,
    TimingMiddleware,
)
from app.llm import router as llm_router
from app.memory import router as memory_router
from app.memory.storage import init_db

logger = logging.getLogger("kaila")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    setup_logging()
    app.state.startup_time = time.time()
    await init_db()
    logger.info(
        "Application startup complete",
        extra={
            "app": settings.app_name,
            "version": settings.app_version,
            "env": settings.app_env,
        },
    )
    yield
    logger.info("Application shutdown complete")


app = FastAPI(
    title="KAILA Backend",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(RequestIDMiddleware)
app.add_middleware(TimingMiddleware)
app.add_middleware(SecurityHeadersMiddleware)

app.include_router(health_router, prefix="/api/v1", tags=["health"])
app.include_router(llm_router, prefix="/api/v1")
app.include_router(memory_router, prefix="/api/v1")

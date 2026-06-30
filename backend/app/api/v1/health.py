from __future__ import annotations

import time
from typing import Annotated

from fastapi import APIRouter, Depends, Request

from app.llm.schemas import LLMHealthResponse
from app.llm.services.llm_service import LLMService

router = APIRouter()


def _get_llm_health_service() -> LLMService:
    return LLMService()


@router.get("/health")
async def health_check(request: Request) -> dict[str, object]:
    uptime = time.time() - request.app.state.startup_time
    return {
        "status": "healthy",
        "version": "0.1.0",
        "uptime": round(uptime, 2),
        "request_id": request.state.request_id,
    }


@router.get("/health/llm", response_model=LLMHealthResponse)
async def llm_health(
    service: Annotated[LLMService, Depends(_get_llm_health_service)],
) -> LLMHealthResponse:
    health_data = await service.health()
    return LLMHealthResponse(
        provider=health_data.get("provider", "unknown"),
        model=health_data.get("model", "unknown"),
        status=health_data.get("status", "unknown"),
        latency=health_data.get("latency", 0.0),
    )

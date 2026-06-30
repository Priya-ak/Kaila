from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.llm.dependencies import get_llm_service
from app.llm.exceptions import ProviderNotFoundError
from app.llm.schemas import ChatRequest, ChatResponse, HealthResponse, ProviderList
from app.llm.service import LLMService

router = APIRouter(prefix="/llm", tags=["llm"])


@router.get("/health", response_model=HealthResponse)
async def health(
    service: Annotated[LLMService, Depends(get_llm_service)],
) -> HealthResponse:
    return await service.health()


@router.get("/providers", response_model=ProviderList)
async def list_providers(
    service: Annotated[LLMService, Depends(get_llm_service)],
) -> ProviderList:
    return await service.get_providers()


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    service: Annotated[LLMService, Depends(get_llm_service)],
) -> ChatResponse:
    try:
        return await service.chat(request)
    except ProviderNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        ) from e

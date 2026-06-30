from __future__ import annotations

from app.llm.models import LLMRequest
from app.llm.schemas import (
    ChatRequest,
    ChatResponse,
    HealthResponse,
    ProviderInfo,
    ProviderList,
)
from app.llm.services.llm_service import LLMService as _LLMService


class LLMService:
    def __init__(self) -> None:
        self._service = _LLMService()

    async def chat(self, request: ChatRequest) -> ChatResponse:
        llm_request = LLMRequest(
            prompt=request.message or request.prompt,
            system_prompt=None,
            temperature=getattr(request, "temperature", 0.7),
            max_tokens=getattr(request, "max_tokens", 2048),
            stream=False,
            model=getattr(request, "model", None) or None,
        )
        response = await self._service.generate(llm_request)
        model = request.model or response.model_name or "llama3"
        return ChatResponse(
            text=response.text,
            tokens=response.tokens,
            finish_reason=response.finish_reason,
            latency=response.latency,
            model_name=response.model_name,
            model=model,
            message=response.text,
            provider=request.provider,
        )

    async def get_providers(self) -> ProviderList:
        names = await self._service.list_providers()
        return ProviderList(
            providers=[
                ProviderInfo(name=name, available=True) for name in names
            ],
        )

    async def health(self, provider_name: str = "ollama") -> HealthResponse:
        health_data = await self._service.health()
        return HealthResponse(
            status=health_data.get("status", "unknown"),
            provider=health_data.get("provider", provider_name),
            models=health_data.get("models", []),
        )

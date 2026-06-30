from __future__ import annotations

import asyncio
import logging
import time
from typing import Any

from app.core.config import settings
from app.llm.exceptions import (
    LLMConnectionError,
    LLMTimeoutError,
    ProviderNotFoundError,
)
from app.llm.models import LLMRequest, LLMResponse
from app.llm.providers import ProviderFactory

logger = logging.getLogger("kaila.llm")


class LLMService:
    def __init__(self) -> None:
        self._provider_name: str = settings.llm_provider

    async def generate(self, request: LLMRequest) -> LLMResponse:
        provider = self._get_provider()
        model = request.model or settings.ollama_model
        start = time.monotonic()

        for attempt in range(1, settings.llm_retries + 1):
            try:
                logger.info(
                    "LLM generate call",
                    extra={
                        "provider": self._provider_name,
                        "model": model,
                        "attempt": attempt,
                        "max_retries": settings.llm_retries,
                    },
                )
                result = await asyncio.wait_for(
                    provider.generate(
                        model=model,
                        prompt=request.prompt,
                        system_prompt=request.system_prompt,
                        temperature=request.temperature,
                        max_tokens=request.max_tokens,
                    ),
                    timeout=settings.llm_timeout,
                )
                latency = time.monotonic() - start
                logger.info(
                    "LLM generate success",
                    extra={
                        "provider": self._provider_name,
                        "model": model,
                        "latency": round(latency, 3),
                        "tokens": result.get("tokens", 0),
                    },
                )
                return LLMResponse(
                    text=result.get("text", ""),
                    tokens=result.get("tokens", 0),
                    finish_reason=result.get("finish_reason", "stop"),
                    latency=latency,
                    model_name=result.get("model_name", model),
                )
            except TimeoutError as e:
                logger.warning(
                    "LLM generate timeout",
                    extra={
                        "provider": self._provider_name,
                        "model": model,
                        "attempt": attempt,
                        "timeout": settings.llm_timeout,
                    },
                )
                if attempt == settings.llm_retries:
                    raise LLMTimeoutError(
                        f"LLM request timed out after {settings.llm_timeout}s "
                        f"({settings.llm_retries} retries)"
                    ) from e
                await asyncio.sleep(2 ** (attempt - 1))
            except LLMConnectionError:
                raise
            except Exception as e:
                logger.error(
                    "LLM generate failed",
                    extra={
                        "provider": self._provider_name,
                        "model": model,
                        "attempt": attempt,
                        "error": str(e),
                    },
                )
                if attempt == settings.llm_retries:
                    raise LLMConnectionError(
                        f"Failed to generate after {settings.llm_retries} attempts: {e}"
                    ) from e
                await asyncio.sleep(2 ** (attempt - 1))

        raise LLMConnectionError("Unexpected error in LLM generate")

    async def stream(
        self, request: LLMRequest
    ) -> Any:
        provider = self._get_provider()
        model = request.model or settings.ollama_model

        logger.info(
            "LLM stream call",
            extra={
                "provider": self._provider_name,
                "model": model,
            },
        )

        async for chunk in provider.stream(
            model=model,
            prompt=request.prompt,
            system_prompt=request.system_prompt,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
        ):
            yield chunk

    async def health(self) -> dict[str, Any]:
        provider = self._get_provider()
        start = time.monotonic()
        try:
            health_data = await asyncio.wait_for(
                provider.health(),
                timeout=10,
            )
            models = await asyncio.wait_for(
                provider.model_list(),
                timeout=10,
            )
            latency = time.monotonic() - start
            return {
                "provider": self._provider_name,
                "model": settings.ollama_model,
                "status": health_data.get("status", "unknown"),
                "latency": round(latency, 3),
                "models": models,
            }
        except Exception:
            latency = time.monotonic() - start
            return {
                "provider": self._provider_name,
                "model": settings.ollama_model,
                "status": "unavailable",
                "latency": round(latency, 3),
                "models": [],
            }

    async def list_providers(self) -> list[str]:
        return ProviderFactory.get_available_providers()

    def _get_provider(self) -> Any:
        try:
            return ProviderFactory.create(self._provider_name)
        except ProviderNotFoundError:
            logger.error(
                "Provider not found",
                extra={"provider": self._provider_name},
            )
            raise

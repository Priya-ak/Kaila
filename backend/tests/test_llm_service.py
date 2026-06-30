from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any
from unittest.mock import patch

import pytest

from app.llm.exceptions import LLMConnectionError, LLMTimeoutError
from app.llm.models import LLMRequest
from app.llm.providers.base import LLMProvider
from app.llm.services.llm_service import LLMService

pytestmark = pytest.mark.asyncio


class MockProvider(LLMProvider):
    async def generate(  # noqa: ARG002
        self,
        model: str,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> dict[str, Any]:
        return {
            "text": f"Response to: {prompt}",
            "tokens": 10,
            "finish_reason": "stop",
            "model_name": model,
        }

    async def stream(  # noqa: ARG002
        self,
        model: str,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> AsyncIterator[str]:
        yield "chunk1"
        yield "chunk2"

    async def health(self) -> dict[str, Any]:
        return {"status": "ok", "provider": "ollama"}

    async def model_list(self) -> list[str]:
        return ["llama3.2", "mistral"]


class FailingProvider(LLMProvider):
    async def generate(  # noqa: ARG002
        self,
        model: str,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> dict[str, Any]:
        msg = "Connection refused"
        raise ConnectionError(msg)

    async def stream(  # noqa: ARG002
        self,
        model: str,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> AsyncIterator[str]:
        yield ""

    async def health(self) -> dict[str, Any]:
        return {"status": "unavailable"}

    async def model_list(self) -> list[str]:
        return []


class TimeoutProvider(LLMProvider):
    async def generate(  # noqa: ARG002
        self,
        model: str,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> dict[str, Any]:
        import asyncio
        await asyncio.sleep(0.5)
        return {"text": ""}

    async def stream(  # noqa: ARG002
        self,
        model: str,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> AsyncIterator[str]:
        yield ""

    async def health(self) -> dict[str, Any]:
        return {"status": "ok"}

    async def model_list(self) -> list[str]:
        return []


@pytest.fixture
def service() -> LLMService:
    svc = LLMService()
    svc._provider_name = "ollama"
    return svc


class TestLLMServiceGenerate:
    async def test_generate_returns_response(self, service: LLMService) -> None:
        with patch(
            "app.llm.services.llm_service.ProviderFactory.create",
            return_value=MockProvider(),
        ):
            request = LLMRequest(prompt="Hello")
            response = await service.generate(request)

            assert response.text == "Response to: Hello"
            assert response.tokens == 10
            assert response.finish_reason == "stop"
            assert response.latency >= 0

    async def test_generate_retries_on_failure(self, service: LLMService) -> None:
        with patch(
            "app.llm.services.llm_service.ProviderFactory.create",
            return_value=FailingProvider(),
        ):
            request = LLMRequest(prompt="Hello")
            with pytest.raises(LLMConnectionError):
                await service.generate(request)

    async def test_generate_raises_timeout(self, service: LLMService) -> None:
        with (
            patch(
                "app.llm.services.llm_service.ProviderFactory.create",
                return_value=TimeoutProvider(),
            ),
            patch("app.llm.services.llm_service.settings.llm_timeout", 0.1),
            patch("app.llm.services.llm_service.settings.llm_retries", 1),
        ):
            request = LLMRequest(prompt="Hello")
            with pytest.raises(LLMTimeoutError):
                await service.generate(request)


class TestLLMServiceHealth:
    async def test_health_returns_status(self, service: LLMService) -> None:
        with patch(
            "app.llm.services.llm_service.ProviderFactory.create",
            return_value=MockProvider(),
        ):
            result = await service.health()

            assert result["status"] == "ok"
            assert result["provider"] == "ollama"
            assert result["model"] == "llama3.2"
            assert "latency" in result
            assert "models" in result

    async def test_health_returns_unavailable_on_error(
        self, service: LLMService
    ) -> None:
        with patch(
            "app.llm.services.llm_service.ProviderFactory.create",
            return_value=FailingProvider(),
        ):
            result = await service.health()

            assert result["status"] == "unavailable"
            assert result["provider"] == "ollama"


class TestLLMServiceListProviders:
    async def test_list_providers_returns_names(self, service: LLMService) -> None:
        with patch(
            "app.llm.services.llm_service.ProviderFactory.get_available_providers",
            return_value=["ollama", "openai"],
        ):
            providers = await service.list_providers()
            assert "ollama" in providers
            assert "openai" in providers

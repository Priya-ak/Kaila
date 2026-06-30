from __future__ import annotations

from typing import Any

import pytest
from httpx import AsyncClient

from app.llm.dependencies import get_llm_service
from app.llm.schemas import (
    ChatResponse,
    HealthResponse,
    ProviderInfo,
    ProviderList,
)
from app.llm.service import LLMService

pytestmark = pytest.mark.asyncio

BASE = "/api/v1/llm"


class MockLLMService(LLMService):
    async def chat(self, request: Any) -> ChatResponse:
        if request.provider and request.provider not in ("ollama",):
            from app.llm.exceptions import ProviderNotFoundError
            raise ProviderNotFoundError(f"Unknown provider: {request.provider}")
        model = request.model or "llama3"
        return ChatResponse(
            text=f"Mock response from {model}",
            tokens=10,
            finish_reason="stop",
            latency=0.1,
            model_name=model,
            model=model,
            message=f"Mock response from {model}",
            provider=request.provider or "ollama",
        )

    async def get_providers(self) -> ProviderList:
        return ProviderList(
            providers=[ProviderInfo(name="ollama", available=True)],
        )

    async def health(self, provider_name: str = "ollama") -> HealthResponse:
        return HealthResponse(
            status="ok",
            provider=provider_name,
            models=["llama3", "mistral"],
        )


@pytest.fixture(autouse=True)
def _override_llm_service() -> None:
    from app.main import app as application

    application.dependency_overrides[get_llm_service] = lambda: MockLLMService()


class TestLLMHealth:
    async def test_health_returns_ok(self, client: AsyncClient) -> None:
        response = await client.get(f"{BASE}/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["provider"] == "ollama"

    async def test_health_returns_models(self, client: AsyncClient) -> None:
        response = await client.get(f"{BASE}/health")
        assert response.status_code == 200
        data = response.json()
        assert "models" in data
        assert len(data["models"]) > 0

    async def test_health_has_security_headers(self, client: AsyncClient) -> None:
        response = await client.get(f"{BASE}/health")
        assert response.headers["X-Content-Type-Options"] == "nosniff"


class TestLLMProviders:
    async def test_providers_list(self, client: AsyncClient) -> None:
        response = await client.get(f"{BASE}/providers")
        assert response.status_code == 200
        data = response.json()
        assert "providers" in data
        assert len(data["providers"]) > 0

    async def test_providers_includes_ollama(self, client: AsyncClient) -> None:
        response = await client.get(f"{BASE}/providers")
        data = response.json()
        names = [p["name"] for p in data["providers"]]
        assert "ollama" in names

    async def test_providers_indicates_available(self, client: AsyncClient) -> None:
        response = await client.get(f"{BASE}/providers")
        data = response.json()
        for provider in data["providers"]:
            assert provider["available"] is True


class TestLLMChat:
    async def test_chat_returns_placeholder(self, client: AsyncClient) -> None:
        response = await client.post(
            f"{BASE}/chat",
            json={
                "message": "Hello, KAILA",
                "provider": "ollama",
                "model": "llama3",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert data["provider"] == "ollama"
        assert data["model"] == "llama3"

    async def test_chat_response_contains_model_name(
        self, client: AsyncClient
    ) -> None:
        response = await client.post(
            f"{BASE}/chat",
            json={
                "message": "Hello",
                "provider": "ollama",
                "model": "mistral",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert "mistral" in data["message"]

    async def test_chat_defaults_provider_and_model(
        self, client: AsyncClient
    ) -> None:
        response = await client.post(
            f"{BASE}/chat",
            json={"message": "Hello"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["provider"] == "ollama"
        assert data["model"] == "llama3"

    async def test_chat_empty_message_returns_422(
        self, client: AsyncClient
    ) -> None:
        response = await client.post(
            f"{BASE}/chat",
            json={"message": ""},
        )
        assert response.status_code == 422

    async def test_chat_missing_message_returns_422(
        self, client: AsyncClient
    ) -> None:
        response = await client.post(f"{BASE}/chat", json={})
        assert response.status_code == 422

    async def test_chat_invalid_provider_returns_500(
        self, client: AsyncClient
    ) -> None:
        response = await client.post(
            f"{BASE}/chat",
            json={
                "message": "Hello",
                "provider": "nonexistent",
            },
        )
        assert response.status_code == 500

    async def test_chat_has_request_id(self, client: AsyncClient) -> None:
        response = await client.post(
            f"{BASE}/chat",
            json={"message": "Hello"},
        )
        assert "X-Request-ID" in response.headers


class TestLLMProvidersEndpointSecurity:
    async def test_providers_has_security_headers(
        self, client: AsyncClient
    ) -> None:
        response = await client.get(f"{BASE}/providers")
        assert response.headers["X-Content-Type-Options"] == "nosniff"

    async def test_providers_has_request_id(self, client: AsyncClient) -> None:
        response = await client.get(f"{BASE}/providers")
        assert "X-Request-ID" in response.headers

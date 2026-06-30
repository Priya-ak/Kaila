from __future__ import annotations

from typing import Any

import pytest
from httpx import AsyncClient

from app.api.v1.health import _get_llm_health_service
from app.llm.services.llm_service import LLMService

pytestmark = pytest.mark.asyncio


class MockLLMHealthService(LLMService):
    async def health(self) -> dict[str, Any]:
        return {
            "provider": "ollama",
            "model": "llama3.2",
            "status": "ok",
            "latency": 0.042,
            "models": ["llama3.2"],
        }


@pytest.fixture(autouse=True)
def _override_health_service() -> None:
    from app.main import app

    app.dependency_overrides[_get_llm_health_service] = lambda: MockLLMHealthService()


class TestLLMHealthEndpoint:
    async def test_health_llm_returns_200(self, client: AsyncClient) -> None:
        response = await client.get("/api/v1/health/llm")
        assert response.status_code == 200

    async def test_health_llm_returns_provider(self, client: AsyncClient) -> None:
        response = await client.get("/api/v1/health/llm")
        data = response.json()
        assert data["provider"] == "ollama"

    async def test_health_llm_returns_model(self, client: AsyncClient) -> None:
        response = await client.get("/api/v1/health/llm")
        data = response.json()
        assert data["model"] == "llama3.2"

    async def test_health_llm_returns_status(self, client: AsyncClient) -> None:
        response = await client.get("/api/v1/health/llm")
        data = response.json()
        assert data["status"] == "ok"

    async def test_health_llm_returns_latency(self, client: AsyncClient) -> None:
        response = await client.get("/api/v1/health/llm")
        data = response.json()
        assert isinstance(data["latency"], float)
        assert data["latency"] >= 0

    async def test_health_llm_has_security_headers(self, client: AsyncClient) -> None:
        response = await client.get("/api/v1/health/llm")
        assert response.headers["X-Content-Type-Options"] == "nosniff"

    async def test_health_llm_has_request_id(self, client: AsyncClient) -> None:
        response = await client.get("/api/v1/health/llm")
        assert "X-Request-ID" in response.headers

    async def test_health_llm_has_process_time_header(
        self, client: AsyncClient
    ) -> None:
        response = await client.get("/api/v1/health/llm")
        assert "X-Process-Time" in response.headers

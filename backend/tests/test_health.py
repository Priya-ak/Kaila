import time

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.fixture(autouse=True)
def _setup_app_state() -> None:
    app.state.startup_time = time.time()


@pytest.fixture
def client() -> AsyncClient:
    transport = ASGITransport(app=app)
    return AsyncClient(transport=transport, base_url="http://test")


async def test_health_endpoint_returns_200(client: AsyncClient) -> None:
    async with client:
        response = await client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["version"] == "0.1.0"
        assert isinstance(data["uptime"], float)
        assert data["uptime"] >= 0
        assert isinstance(data["request_id"], str)


async def test_health_returns_request_id_header(client: AsyncClient) -> None:
    async with client:
        response = await client.get("/api/v1/health")
        assert "X-Request-ID" in response.headers
        assert len(response.headers["X-Request-ID"]) > 0


async def test_health_returns_process_time_header(client: AsyncClient) -> None:
    async with client:
        response = await client.get("/api/v1/health")
        assert "X-Process-Time" in response.headers
        assert float(response.headers["X-Process-Time"]) >= 0


async def test_health_returns_security_headers(client: AsyncClient) -> None:
    async with client:
        response = await client.get("/api/v1/health")
        assert response.headers["X-Content-Type-Options"] == "nosniff"
        assert response.headers["X-Frame-Options"] == "DENY"
        assert response.headers["Referrer-Policy"] == "strict-origin-when-cross-origin"
        assert response.headers["Permissions-Policy"] == "interest-cohort=()"

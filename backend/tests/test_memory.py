from typing import Any

import pytest
from httpx import AsyncClient

pytestmark = pytest.mark.asyncio

BASE = "/api/v1/memory"

SAMPLE_MEMORY = {
    "title": "Test Memory",
    "content": "This is a test memory entry",
    "memory_type": "note",
    "importance": 5,
    "tags": ["test", "memory"],
    "metadata": {"source": "unit-test"},
}


async def _create_memory(
    client: AsyncClient, data: dict[str, Any] | None = None
) -> dict[str, Any]:
    payload = data or SAMPLE_MEMORY
    response = await client.post(f"{BASE}/", json=payload)
    assert response.status_code == 201
    return dict(response.json())


class TestCreateMemory:
    async def test_create_memory_returns_201(self, client: AsyncClient) -> None:
        response = await client.post(f"{BASE}/", json=SAMPLE_MEMORY)
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == SAMPLE_MEMORY["title"]
        assert data["content"] == SAMPLE_MEMORY["content"]
        assert data["memory_type"] == SAMPLE_MEMORY["memory_type"]
        assert data["importance"] == SAMPLE_MEMORY["importance"]
        assert data["tags"] == SAMPLE_MEMORY["tags"]
        assert data["metadata"] == SAMPLE_MEMORY["metadata"]
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data

    async def test_create_memory_with_minimal_fields(self, client: AsyncClient) -> None:
        payload = {
            "title": "Minimal",
            "content": "Minimal content",
            "memory_type": "note",
        }
        response = await client.post(f"{BASE}/", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Minimal"
        assert data["importance"] == 1
        assert data["tags"] == []
        assert data["metadata"] == {}

    async def test_create_memory_empty_title_returns_422(
        self, client: AsyncClient
    ) -> None:
        payload = {**SAMPLE_MEMORY, "title": ""}
        response = await client.post(f"{BASE}/", json=payload)
        assert response.status_code == 422

    async def test_create_memory_missing_required_returns_422(
        self, client: AsyncClient
    ) -> None:
        response = await client.post(f"{BASE}/", json={})
        assert response.status_code == 422


class TestGetMemory:
    async def test_get_memory_by_id(self, client: AsyncClient) -> None:
        created = await _create_memory(client)
        response = await client.get(f"{BASE}/{created['id']}")
        assert response.status_code == 200
        assert response.json()["id"] == created["id"]

    async def test_get_memory_not_found_returns_404(self, client: AsyncClient) -> None:
        response = await client.get(f"{BASE}/99999")
        assert response.status_code == 404

    async def test_get_memory_invalid_id_returns_422(self, client: AsyncClient) -> None:
        response = await client.get(f"{BASE}/abc")
        assert response.status_code == 422


class TestListMemories:
    async def test_list_memories_returns_paginated_results(
        self, client: AsyncClient
    ) -> None:
        for i in range(5):
            await _create_memory(client, {**SAMPLE_MEMORY, "title": f"Memory {i}"})

        response = await client.get(f"{BASE}/")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 5
        assert len(data["items"]) == 5
        assert data["skip"] == 0
        assert data["limit"] == 100

    async def test_list_memories_with_pagination(self, client: AsyncClient) -> None:
        for i in range(5):
            await _create_memory(client, {**SAMPLE_MEMORY, "title": f"Memory {i}"})

        response = await client.get(f"{BASE}/?skip=2&limit=2")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 5
        assert len(data["items"]) == 2
        assert data["skip"] == 2
        assert data["limit"] == 2

    async def test_list_memories_empty(self, client: AsyncClient) -> None:
        response = await client.get(f"{BASE}/")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert data["items"] == []


class TestUpdateMemory:
    async def test_update_memory_all_fields(self, client: AsyncClient) -> None:
        created = await _create_memory(client)
        updates = {
            "title": "Updated Title",
            "content": "Updated content",
            "memory_type": "reminder",
            "importance": 10,
            "tags": ["updated"],
            "metadata": {"updated": True},
        }
        response = await client.put(f"{BASE}/{created['id']}", json=updates)
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated Title"
        assert data["content"] == "Updated content"
        assert data["memory_type"] == "reminder"
        assert data["importance"] == 10
        assert data["tags"] == ["updated"]
        assert data["metadata"] == {"updated": True}

    async def test_update_memory_partial(self, client: AsyncClient) -> None:
        created = await _create_memory(client)
        response = await client.put(
            f"{BASE}/{created['id']}", json={"title": "Partial Update"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Partial Update"
        assert data["content"] == SAMPLE_MEMORY["content"]

    async def test_update_memory_not_found(self, client: AsyncClient) -> None:
        response = await client.put(f"{BASE}/99999", json={"title": "Ghost"})
        assert response.status_code == 404


class TestDeleteMemory:
    async def test_delete_memory_returns_204(self, client: AsyncClient) -> None:
        created = await _create_memory(client)
        response = await client.delete(f"{BASE}/{created['id']}")
        assert response.status_code == 204

    async def test_delete_memory_removes_it(self, client: AsyncClient) -> None:
        created = await _create_memory(client)
        await client.delete(f"{BASE}/{created['id']}")
        response = await client.get(f"{BASE}/{created['id']}")
        assert response.status_code == 404

    async def test_delete_memory_not_found(self, client: AsyncClient) -> None:
        response = await client.delete(f"{BASE}/99999")
        assert response.status_code == 404


class TestSearchMemory:
    async def test_search_memory_by_title(self, client: AsyncClient) -> None:
        await _create_memory(
            client, {**SAMPLE_MEMORY, "title": "Unique Findable Memory"}
        )
        await _create_memory(client, {**SAMPLE_MEMORY, "title": "Other Memory"})

        response = await client.get(f"{BASE}/search?q=Unique")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["title"] == "Unique Findable Memory"

    async def test_search_memory_by_content(self, client: AsyncClient) -> None:
        await _create_memory(
            client, {**SAMPLE_MEMORY, "content": "Special secret content here"}
        )

        response = await client.get(f"{BASE}/search?q=secret")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1

    async def test_search_memory_no_results(self, client: AsyncClient) -> None:
        response = await client.get(f"{BASE}/search?q=nonexistent")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert data["items"] == []

    async def test_search_memory_empty_query_returns_422(
        self, client: AsyncClient
    ) -> None:
        response = await client.get(f"{BASE}/search?q=")
        assert response.status_code == 422


class TestSecurityAndMiddleware:
    async def test_memory_endpoints_have_request_id(self, client: AsyncClient) -> None:
        response = await client.get(f"{BASE}/")
        assert "X-Request-ID" in response.headers

    async def test_memory_endpoints_have_security_headers(
        self, client: AsyncClient
    ) -> None:
        response = await client.get(f"{BASE}/")
        assert response.headers["X-Content-Type-Options"] == "nosniff"
        assert response.headers["X-Frame-Options"] == "DENY"

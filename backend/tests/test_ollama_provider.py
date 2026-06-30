from __future__ import annotations

from collections.abc import AsyncGenerator
from typing import Any
from unittest.mock import AsyncMock, MagicMock

import httpx
import pytest

from app.llm.exceptions import LLMConnectionError, LLMTimeoutError
from app.llm.providers.ollama_provider import OllamaProvider

pytestmark = pytest.mark.asyncio


def _make_mock_response(status_code: int = 200, json_data: dict[str, Any] | None = None) -> AsyncMock:  # noqa: E501
    mock = AsyncMock(spec=httpx.Response)
    mock.status_code = status_code
    mock.json = MagicMock(return_value=json_data or {})
    return mock


class TestOllamaProviderGenerate:
    async def test_generate_returns_parsed_response(self) -> None:
        mock_response = _make_mock_response(
            json_data={
                "model": "llama3.2",
                "response": "Hello, world!",
                "done": True,
                "done_reason": "stop",
                "eval_count": 5,
            },
        )
        mock_client = AsyncMock(spec=httpx.AsyncClient)
        mock_client.post = AsyncMock(return_value=mock_response)

        provider = OllamaProvider()
        provider._client = mock_client

        result = await provider.generate(
            model="llama3.2",
            prompt="Say hello",
        )

        assert result["text"] == "Hello, world!"
        assert result["tokens"] == 5
        assert result["finish_reason"] == "stop"
        assert result["model_name"] == "llama3.2"
        mock_client.post.assert_called_once()

    async def test_generate_includes_system_prompt(self) -> None:
        mock_response = _make_mock_response(
            json_data={
                "model": "llama3.2",
                "response": "OK",
                "eval_count": 1,
            },
        )
        mock_client = AsyncMock(spec=httpx.AsyncClient)
        mock_client.post = AsyncMock(return_value=mock_response)

        provider = OllamaProvider()
        provider._client = mock_client

        await provider.generate(
            model="llama3.2",
            prompt="Hi",
            system_prompt="Be polite",
        )

        call_kwargs = mock_client.post.call_args[1]
        assert call_kwargs["json"]["system"] == "Be polite"

    async def test_generate_raises_on_http_error(self) -> None:
        mock_response = _make_mock_response(status_code=500)
        mock_response.raise_for_status.side_effect = httpx.HTTPStatusError(
            "500 error", request=MagicMock(), response=mock_response,
        )
        mock_client = AsyncMock(spec=httpx.AsyncClient)
        mock_client.post = AsyncMock(return_value=mock_response)

        provider = OllamaProvider()
        provider._client = mock_client

        with pytest.raises(LLMConnectionError):
            await provider.generate(model="llama3.2", prompt="Hi")

    async def test_generate_raises_on_timeout(self) -> None:
        mock_client = AsyncMock(spec=httpx.AsyncClient)
        mock_client.post = AsyncMock(side_effect=httpx.TimeoutException("timed out"))

        provider = OllamaProvider()
        provider._client = mock_client

        with pytest.raises(LLMTimeoutError):
            await provider.generate(model="llama3.2", prompt="Hi")

    async def test_generate_raises_on_connection_error(self) -> None:
        mock_client = AsyncMock(spec=httpx.AsyncClient)
        mock_client.post = AsyncMock(side_effect=httpx.ConnectError("refused"))

        provider = OllamaProvider()
        provider._client = mock_client

        with pytest.raises(LLMConnectionError):
            await provider.generate(model="llama3.2", prompt="Hi")

    async def test_generate_passes_options(self) -> None:
        mock_response = _make_mock_response(json_data={"response": "OK"})
        mock_client = AsyncMock(spec=httpx.AsyncClient)
        mock_client.post = AsyncMock(return_value=mock_response)

        provider = OllamaProvider()
        provider._client = mock_client

        await provider.generate(
            model="llama3.2",
            prompt="Hi",
            temperature=0.5,
            max_tokens=100,
        )

        call_kwargs = mock_client.post.call_args[1]
        options = call_kwargs["json"]["options"]
        assert options["temperature"] == 0.5
        assert options["num_predict"] == 100


class TestOllamaProviderStream:
    async def test_stream_yields_text_chunks(self) -> None:
        async def _aiter_lines() -> AsyncGenerator[str, None]:
            for line in [
                '{"response": "Hello"}',
                '{"response": " world"}',
                '{"response": "", "done": true}',
            ]:
                yield line

        mock_response = AsyncMock(spec=httpx.Response)
        mock_response.status_code = 200
        mock_response.aiter_lines = _aiter_lines
        mock_client = AsyncMock(spec=httpx.AsyncClient)
        mock_client.stream.return_value.__aenter__.return_value = mock_response

        provider = OllamaProvider()
        provider._client = mock_client

        chunks: list[str] = []
        async for chunk in provider.stream(model="llama3.2", prompt="Hi"):
            chunks.append(chunk)

        assert chunks == ["Hello", " world"]


class TestOllamaProviderHealth:
    async def test_health_returns_ok_when_available(self) -> None:
        mock_response = _make_mock_response(json_data={"models": []})
        mock_client = AsyncMock(spec=httpx.AsyncClient)
        mock_client.get = AsyncMock(return_value=mock_response)

        provider = OllamaProvider()
        provider._client = mock_client

        result = await provider.health()
        assert result["status"] == "ok"
        assert result["provider"] == "ollama"

    async def test_health_returns_unavailable_on_error(self) -> None:
        mock_client = AsyncMock(spec=httpx.AsyncClient)
        mock_client.get = AsyncMock(side_effect=httpx.ConnectError("refused"))

        provider = OllamaProvider()
        provider._client = mock_client

        result = await provider.health()
        assert result["status"] == "unavailable"
        assert result["provider"] == "ollama"


class TestOllamaProviderModelList:
    async def test_model_list_returns_names(self) -> None:
        mock_response = _make_mock_response(
            json_data={
                "models": [
                    {"name": "llama3.2"},
                    {"name": "mistral"},
                ],
            },
        )
        mock_client = AsyncMock(spec=httpx.AsyncClient)
        mock_client.get = AsyncMock(return_value=mock_response)

        provider = OllamaProvider()
        provider._client = mock_client

        models = await provider.model_list()
        assert models == ["llama3.2", "mistral"]

    async def test_model_list_returns_empty_on_error(self) -> None:
        mock_client = AsyncMock(spec=httpx.AsyncClient)
        mock_client.get = AsyncMock(side_effect=httpx.ConnectError("refused"))

        provider = OllamaProvider()
        provider._client = mock_client

        models = await provider.model_list()
        assert models == []

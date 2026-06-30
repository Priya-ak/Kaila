from __future__ import annotations

import json
import logging
from collections.abc import AsyncIterator
from typing import Any

import httpx

from app.core.config import settings
from app.llm.exceptions import LLMConnectionError, LLMTimeoutError
from app.llm.providers.base import LLMProvider

logger = logging.getLogger("kaila.llm.ollama")


class OllamaProvider(LLMProvider):
    def __init__(self) -> None:
        self._base_url: str = settings.ollama_host.rstrip("/")
        self._client = httpx.AsyncClient(
            base_url=self._base_url,
            timeout=httpx.Timeout(settings.llm_timeout),
        )

    async def generate(
        self,
        model: str,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            },
        }
        if system_prompt:
            payload["system"] = system_prompt

        try:
            response = await self._client.post("/api/generate", json=payload)
            response.raise_for_status()
            data: dict[str, Any] = response.json()
            return {
                "text": data.get("response", ""),
                "tokens": data.get("eval_count", 0),
                "finish_reason": data.get("done_reason", "stop"),
                "model_name": data.get("model", model),
            }
        except httpx.TimeoutException as e:
            raise LLMTimeoutError(
                f"Ollama request timed out: {e}"
            ) from e
        except httpx.HTTPStatusError as e:
            raise LLMConnectionError(
                f"Ollama returned status {e.response.status_code}: {e}"
            ) from e
        except httpx.RequestError as e:
            raise LLMConnectionError(
                f"Failed to connect to Ollama at {self._base_url}: {e}"
            ) from e

    async def stream(
        self,
        model: str,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> AsyncIterator[str]:
        payload: dict[str, Any] = {
            "model": model,
            "prompt": prompt,
            "stream": True,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            },
        }
        if system_prompt:
            payload["system"] = system_prompt

        try:
            async with self._client.stream(
                "POST", "/api/generate", json=payload
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line.strip():
                        continue
                    try:
                        chunk = json.loads(line)
                        text = chunk.get("response", "")
                        if text:
                            yield text
                    except json.JSONDecodeError:
                        continue
        except httpx.TimeoutException as e:
            raise LLMTimeoutError(
                f"Ollama stream timed out: {e}"
            ) from e
        except httpx.RequestError as e:
            raise LLMConnectionError(
                f"Failed to connect to Ollama for streaming: {e}"
            ) from e

    async def health(self) -> dict[str, Any]:
        try:
            response = await self._client.get("/api/tags")
            response.raise_for_status()
            return {"status": "ok", "provider": "ollama"}
        except httpx.RequestError:
            return {"status": "unavailable", "provider": "ollama"}

    async def model_list(self) -> list[str]:
        try:
            response = await self._client.get("/api/tags")
            response.raise_for_status()
            data: dict[str, Any] = response.json()
            models: list[dict[str, Any]] = data.get("models", [])
            return [m["name"] for m in models]
        except (httpx.RequestError, KeyError, json.JSONDecodeError):
            return []

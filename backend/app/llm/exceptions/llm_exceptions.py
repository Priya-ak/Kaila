from __future__ import annotations


class LLMError(Exception):
    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(self.message)


class LLMConnectionError(LLMError):
    def __init__(self, message: str = "Failed to connect to LLM provider") -> None:
        super().__init__(message)


class LLMTimeoutError(LLMError):
    def __init__(self, message: str = "LLM request timed out") -> None:
        super().__init__(message)


class ProviderNotFoundError(LLMError):
    def __init__(self, message: str = "Provider not found") -> None:
        super().__init__(message)


class ProviderNotAvailableError(LLMError):
    def __init__(self, message: str = "Provider not available") -> None:
        super().__init__(message)

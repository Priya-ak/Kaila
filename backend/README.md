# KAILA Backend

FastAPI backend service for the KAILA Personal AI Operating System.

## Architecture

```
app/
├── core/
│   ├── config/           # Configuration system (pydantic-settings)
│   │   ├── __init__.py   # Public API: get_settings(), Settings, Environment
│   │   ├── settings.py   # Strongly typed Settings class
│   │   ├── environment.py# Environment enum + .env file loading
│   │   └── constants.py  # App-wide constants and defaults
│   ├── logging/          # Structured logging setup
│   └── middleware/       # FastAPI middleware stack
│       ├── __init__.py   # Middleware exports
│       ├── request_id.py # X-Request-ID generation
│       ├── timing.py     # X-Process-Time measurement
│       └── security.py   # Security response headers
├── llm/                  # LLM Service Layer
│   ├── providers/        # LLM provider implementations
│   │   ├── __init__.py   # ProviderFactory + exports
│   │   ├── base.py       # LLMProvider abstract class
│   │   ├── ollama_provider.py  # OllamaProvider (httpx-based)
│   │   └── ollama.py     # Backward-compat re-export
│   ├── models/           # Pydantic request/response models
│   │   ├── __init__.py   # Exports
│   │   ├── request.py    # LLMRequest model
│   │   └── response.py   # LLMResponse model
│   ├── services/         # Business logic layer
│   │   ├── __init__.py   # Exports
│   │   └── llm_service.py# LLMService with retry/timeout/logging
│   ├── exceptions/       # LLM exception classes
│   │   ├── __init__.py   # Exports
│   │   └── llm_exceptions.py  # Exception hierarchy
│   ├── schemas.py        # API-level Pydantic schemas (backward compat)
│   ├── service.py        # Top-level service (backward compat)
│   ├── router.py         # REST API routes
│   ├── dependencies.py   # Dependency injection (get_llm_service)
│   └── __init__.py       # Package exports
├── memory/               # Core Memory Engine
│   ├── __init__.py       # Package exports
│   ├── models.py         # SQLAlchemy ORM model
│   ├── schemas.py        # Pydantic request/response schemas
│   ├── repository.py     # Data access layer (repository pattern)
│   ├── service.py        # Business logic layer
│   ├── router.py         # REST API routes
│   ├── storage.py        # Database engine, session factory, get_db
│   └── utils.py          # Helper utilities
├── dependencies/         # FastAPI dependency injection utilities
├── exceptions/           # KAILA exception hierarchy
├── utils/               # Reusable utility functions
├── api/                 # API route definitions (domain-organized)
└── main.py              # Application entry point
```

## Configuration System

All configuration is managed through `app/core/config/`.

Every module must obtain configuration through this system. Never access `os.getenv()` directly.

### Environment Files

The system automatically loads the correct `.env` file based on the environment:

| File | Environment |
|------|-------------|
| `.env.development` | Development (default) |
| `.env.testing` | Testing |
| `.env` | Any environment (fallback) |
| `.env.example` | Template (last fallback) |

Set `KAILA_APP_ENV` to `development`, `testing`, or `production`.

### Settings Class

The `Settings` class in `settings.py` is defined using `pydantic-settings`. All fields are strongly typed and validated.

| Variable | Default | Description |
|----------|---------|-------------|
| `KAILA_APP_NAME` | `KAILA` | Application name |
| `KAILA_APP_VERSION` | `0.1.0` | Application version |
| `KAILA_APP_ENV` | `development` | Runtime environment |
| `KAILA_DEBUG` | `true` | Debug mode |
| `KAILA_HOST` | `0.0.0.0` | Server bind host |
| `KAILA_PORT` | `8000` | Server bind port |
| `KAILA_LOG_LEVEL` | `DEBUG` | Logging level |
| `KAILA_DATABASE_URL` | `sqlite+aiosqlite:///./data/kaila.db` | Database connection URL |
| `KAILA_OLLAMA_HOST` | `http://localhost:11434` | Ollama LLM host |
| `KAILA_OLLAMA_MODEL` | `llama3.2` | Default Ollama model |
| `KAILA_LLM_PROVIDER` | `ollama` | Active LLM provider |
| `KAILA_LLM_TIMEOUT` | `60` | LLM request timeout (seconds) |
| `KAILA_LLM_RETRIES` | `3` | LLM retry count |
| `KAILA_VECTOR_DB_PATH` | `./data/chroma` | Vector database storage path |
| `KAILA_SECRET_KEY` | `change-me...` | Secret key for crypto/signing |
| `KAILA_CORS_ORIGINS` | `["http://localhost:5173","http://localhost:1420"]` | Allowed CORS origins |

### Dependency Injection

```python
from app.core.config import get_settings
from app.core.config import Settings

def my_route(settings: Settings = Depends(get_settings)):
    ...
```

The `get_settings()` function is cached via `@lru_cache` so `Settings` is instantiated only once.

### How to Add New Configuration

1. Add the field to the `Settings` class in `settings.py` with a default value.
2. Add the corresponding environment variable (prefixed with `KAILA_`) to `.env.example`.
3. Use the setting via dependency injection — never access `os.getenv()` directly.

### Validation

- `SECRET_KEY` must be at least 8 characters.
- `PORT` must be between 1 and 65535.
- `APP_ENV` must be one of `development`, `testing`, `production`.

## Middleware Stack

Middleware is registered in `main.py` in this order:

| Middleware | Purpose |
|-----------|---------|
| `CORSMiddleware` | Cross-Origin Resource Sharing |
| `RequestIDMiddleware` | Generates a UUID for every request, stores in `request.state.request_id`, returns as `X-Request-ID` header |
| `TimingMiddleware` | Measures request duration, returns as `X-Process-Time` header (seconds with microsecond precision) |
| `SecurityHeadersMiddleware` | Adds security response headers |

### Security Headers

| Header | Value |
|--------|-------|
| `X-Content-Type-Options` | `nosniff` |
| `X-Frame-Options` | `DENY` |
| `Referrer-Policy` | `strict-origin-when-cross-origin` |
| `Permissions-Policy` | `interest-cohort=()` |

## Lifecycle

The FastAPI `lifespan` handler manages startup and shutdown:

- **Startup**: Configures logging, records startup timestamp, outputs structured log message
- **Shutdown**: Outputs structured shutdown log message

## Health Endpoints

### Application Health

`GET /api/v1/health`

```json
{
    "status": "healthy",
    "version": "0.1.0",
    "uptime": 123.45,
    "request_id": "a1b2c3d4-..."
}
```

### LLM Health

`GET /api/v1/health/llm`

```json
{
    "provider": "ollama",
    "model": "llama3.2",
    "status": "ok",
    "latency": 0.042
}
```

## LLM Service Layer

The `app/llm/` module provides the foundational LLM abstraction layer for all AI interactions. It uses a provider-based architecture where LLM backends (Ollama, OpenAI, etc.) are swappable via a common interface.

### Architecture

```
┌──────────────────────────────────────────────┐
│                 FastAPI Router                │
│               (/api/v1/llm/*)                │
├──────────────────────────────────────────────┤
│               LLMService (top-level)          │
│         Backward-compat wrapper              │
├──────────────────────────────────────────────┤
│           LLMService (services/)              │
│   Retry logic  │  Timeout handling  │ Logging │
├──────────────────────────────────────────────┤
│              ProviderFactory                  │
│         Registry of LLMProvider types         │
├──────────────────────────────────────────────┤
│   ┌────────────┐    ┌────────────┐           │
│   │  Ollama    │    │  (Future)  │           │
│   │  Provider  │    │  Provider  │           │
│   └────────────┘    └────────────┘           │
└──────────────────────────────────────────────┘
```

### Directory Structure

```
llm/
├── providers/              # LLM provider implementations
│   ├── base.py             # LLMProvider abstract base class
│   ├── ollama_provider.py  # OllamaProvider (httpx-based)
│   ├── ollama.py           # Backward-compat alias
│   └── __init__.py         # ProviderFactory + exports
├── services/               # Business logic layer
│   └── llm_service.py      # LLMService with retry/timeout/logging
├── models/                 # Pydantic data models
│   ├── request.py          # LLMRequest (prompt, temperature, etc.)
│   └── response.py         # LLMResponse (text, tokens, latency, etc.)
├── exceptions/             # Exception hierarchy
│   └── llm_exceptions.py   # LLMError, LLMConnectionError, LLMTimeoutError, etc.
├── schemas.py              # API-level Pydantic schemas (backward compat)
├── service.py              # Top-level service (backward compat)
├── router.py               # FastAPI router with endpoints
├── dependencies.py         # Dependency injection (get_llm_service)
└── __init__.py             # Package exports
```

### LLMProvider Interface

All providers must implement the `LLMProvider` abstract class:

| Method | Description |
|--------|-------------|
| `generate()` | Send a prompt and get a complete response |
| `stream()` | Send a prompt and stream the response token by token |
| `health()` | Check provider availability |
| `model_list()` | List available model names from the provider |

```python
class LLMProvider(ABC):
    async def generate(
        self,
        model: str,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> dict[str, Any]: ...

    async def stream(
        self,
        model: str,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> AsyncIterator[str]: ...

    async def health(self) -> dict[str, Any]: ...
    async def model_list(self) -> list[str]: ...
```

### How to Add a New Provider

1. **Create a new provider file** in `app/llm/providers/` (e.g., `openai_provider.py`):

```python
from app.llm.providers.base import LLMProvider

class OpenAIProvider(LLMProvider):
    async def generate(self, model, prompt, ...): ...
    async def stream(self, model, prompt, ...): ...
    async def health(self): ...
    async def model_list(self): ...
```

2. **Register the provider** in `app/llm/providers/__init__.py`:

```python
from app.llm.providers.openai_provider import OpenAIProvider
ProviderFactory.register("openai", OpenAIProvider)
```

3. **Add configuration** for the new provider in `app/core/config/settings.py`:

```python
openai_api_key: str = ""
openai_model: str = "gpt-4"
```

4. **Add tests** in `tests/` (see `test_ollama_provider.py` for reference).

5. **Set `LLM_PROVIDER`** environment variable to the provider name.

### LLMRequest Model

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `prompt` | `str` | (required) | The input prompt text |
| `system_prompt` | `str | None` | `None` | System-level instruction |
| `temperature` | `float` | `0.7` | Sampling temperature (0.0–2.0) |
| `max_tokens` | `int` | `2048` | Maximum tokens to generate |
| `stream` | `bool` | `False` | Enable streaming response |
| `model` | `str | None` | `None` | Model override (uses default if None) |

### LLMResponse Model

| Field | Type | Description |
|-------|------|-------------|
| `text` | `str` | Generated response text |
| `tokens` | `int` | Number of tokens generated |
| `finish_reason` | `str` | Reason generation stopped (stop, length, etc.) |
| `latency` | `float` | Total request latency in seconds |
| `model_name` | `str` | Model used for generation |

### REST API

All endpoints are prefixed with `/api/v1/llm`.

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/llm/health` | LLM health check |
| `GET` | `/llm/providers` | List available providers |
| `POST` | `/llm/chat` | Send a chat message |

### Chat Endpoint

`POST /api/v1/llm/chat`

```json
{
    "message": "Hello, KAILA",
    "provider": "ollama",
    "model": "llama3.2"
}
```

Response:

```json
{
    "text": "Hello! How can I help you today?",
    "tokens": 42,
    "finish_reason": "stop",
    "latency": 1.234,
    "model_name": "llama3.2",
    "model": "llama3.2",
    "message": "Hello! How can I help you today?",
    "provider": "ollama"
}
```

### Dependency Injection

```python
from app.llm.dependencies import get_llm_service
from app.llm.service import LLMService

async def my_handler(
    service: LLMService = Depends(get_llm_service),
) -> None:
    ...
```

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OLLAMA_HOST` | `http://localhost:11434` | Ollama server URL |
| `OLLAMA_MODEL` | `llama3.2` | Default Ollama model |
| `LLM_PROVIDER` | `ollama` | Active provider name |
| `LLM_TIMEOUT` | `60` | Request timeout in seconds |
| `LLM_RETRIES` | `3` | Number of retry attempts |

## Memory Engine

The `app/memory/` module implements KAILA's foundational local memory subsystem using SQLAlchemy + SQLite.

### Memory Model

| Field | Type | Description |
|-------|------|-------------|
| `id` | Integer | Primary key (auto-increment) |
| `title` | String | Memory title |
| `content` | Text | Memory content body |
| `memory_type` | String | Categorization tag (e.g. "note", "reminder") |
| `importance` | Integer | Priority level 1–10 |
| `tags` | JSON | List of string tags |
| `metadata` | JSON | Arbitrary key-value metadata |
| `created_at` | DateTime | Auto-set on creation |
| `updated_at` | DateTime | Auto-updated on modification |

### REST API

All endpoints are prefixed with `/api/v1/memory`.

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/` | Create a new memory |
| `GET` | `/` | List memories (paginated) |
| `GET` | `/search?q=` | Full-text search by title/content |
| `GET` | `/{id}` | Get memory by ID |
| `PUT` | `/{id}` | Update memory fields |
| `DELETE` | `/{id}` | Delete memory |

### Architecture

```
memory/
├── storage.py     # Engine, session factory, get_db() dependency
├── models.py      # SQLAlchemy ORM Memory model
├── schemas.py     # Pydantic request/response schemas
├── repository.py  # Repository pattern for CRUD operations
├── service.py     # Business logic layer
├── router.py      # FastAPI router with all endpoints
└── utils.py       # Helper utilities
```

### Dependency Injection

```python
from app.memory.storage import get_db
from app.memory.service import MemoryService

async def my_handler(db: AsyncSession = Depends(get_db)) -> None:
    service = MemoryService(db)
    ...
```

## Development

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\Activate
pip install -r requirements/dev.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Testing

```bash
pytest tests/ -v --cov=app
```

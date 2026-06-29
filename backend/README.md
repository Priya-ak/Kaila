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
│   └── logging/          # Structured logging setup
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

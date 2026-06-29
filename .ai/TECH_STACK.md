# KAILA Technology Stack

## Stack Overview
KAILA is designed around a local-first desktop application with a modern web frontend, a Python backend, structured memory services, and an AI orchestration layer that can grow into cloud deployment later without changing the core product model.

## Canonical Stack
### Desktop Shell
- Tauri

### Frontend
- React
- TypeScript
- Vite
- Tailwind CSS

### Backend
- FastAPI
- Python 3.12+

### Data Storage
- SQLite for structured local persistence
- ChromaDB for semantic memory
- PostgreSQL as the future scalable relational backend

### AI and Reasoning
- Ollama for local model serving
- Qwen 3 as the default model
- LangGraph for orchestration and workflow coordination

### Speech
- Faster Whisper for speech-to-text
- Piper for text-to-speech

### Containerization and Delivery
- Docker
- Git
- GitHub

## Current Architectural Intent
The current stack is optimized for:

- Local execution.
- Offline usability.
- Fast iteration on a desktop application.
- Clear separation between UI, orchestration, memory, and domain logic.
- Minimal dependence on external services.

## Technology Responsibilities
### Tauri
Provides the desktop application container and enables a secure bridge between the frontend and local system capabilities.

### React + TypeScript + Vite
Provide the interactive user interface, stateful user workflows, and responsive rendering for conversation, memory, automation, and settings.

### FastAPI + Python
Provide API endpoints, backend orchestration, business logic, local service integration, and domain-aligned application services.

### SQLite
Stores reliable structured data locally, including user settings, sessions, metadata, and operational records.

### ChromaDB
Stores semantic and embedding-based memory so KAILA can retrieve meaningfully related context over time.

### LangGraph
Coordinates multi-step AI workflows, agent routing, planning, and controlled execution.

### Ollama + Qwen 3
Enable local model inference and keep the product usable without external API dependence.

### Whisper and Piper
Provide the voice pipeline for natural spoken interaction.

## Technology Selection Rationale
The stack favors:

- Local control over remote dependency.
- Mature tooling over novelty.
- Clear type and schema boundaries.
- A strong path from prototype to production and then to scale.

The chosen technologies support the product mission while leaving room for future cloud, mobile, and enterprise layers.

## Approved Future Additions
The following additions are consistent with the architecture when needed:

- PostgreSQL for cloud or enterprise persistence.
- Background job infrastructure for long-running workflows.
- Additional vector or retrieval layers if operational need justifies them.
- Mobile clients that consume the same domain APIs.
- Plugin or marketplace infrastructure when the product reaches that phase.

## Tooling Expectations
Development should use:

- Type checking.
- Linting.
- Formatting.
- Unit and integration testing.
- Structured logging.
- Environment-based configuration.

## Stack Boundaries
The stack must remain disciplined:

- Business rules belong in Python domain and service layers, not inside prompts.
- UI code belongs in the frontend and should not own backend logic.
- AI orchestration should coordinate work, not replace application architecture.
- Persistence should be abstracted enough to support future storage evolution.

## Non-Negotiable Constraints
- Local-first behavior must remain intact.
- Sensitive values must come from environment variables.
- Production-quality code is required.
- Placeholder implementations are not acceptable.
- The system must remain understandable and maintainable as it expands.


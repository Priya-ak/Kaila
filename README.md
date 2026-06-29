# KAILA

**Your Personal AI Operating System**

KAILA is a local-first, voice-first Personal AI Operating System designed to understand, remember, reason, guide, automate, and continuously help users achieve personal and professional growth.

## Requirements

- **Python** 3.12+
- **Node.js** 20+
- **Rust** (for Tauri desktop)
- **Docker** (optional, for containerized development)

## Project Structure

```
KAILA/
├── .ai/                 # AI system prompts and specifications
├── .agents/             # Agent configurations
├── backend/             # FastAPI backend service
│   ├── app/
│   │   ├── api/        # API routes (v1)
│   │   └── core/       # Configuration, logging, database
│   └── requirements/   # Python dependencies
├── frontend/            # React + TypeScript + Vite
│   └── src/
│       ├── components/  # Shared components
│       └── pages/      # Route pages
├── src-tauri/           # Tauri desktop configuration
├── shared/              # Shared types and utilities
├── docker/              # Dockerfile definitions
├── scripts/             # Development helper scripts
├── tests/               # Test suites
├── .github/workflows/   # CI/CD pipelines
├── docker-compose.yml   # Docker Compose configuration
├── .env.example         # Environment variable template
└── .gitignore
```

## Installation

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements/base.txt
```

### Frontend

```bash
cd frontend
npm install
```

## Development

### Start Backend

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000` and interactive docs at `http://localhost:8000/docs`.

### Start Frontend

```bash
cd frontend
npm run dev
```

The frontend will be available at `http://localhost:5173`.

### Start Desktop (Tauri)

```bash
npx tauri dev
```

### Using Docker

```bash
docker-compose up --build
```

### Helper Scripts

```bash
.\scripts\start-backend.ps1     # Start backend only
.\scripts\start-frontend.ps1    # Start frontend only
.\scripts\start-desktop.ps1     # Start Tauri desktop
.\scripts\dev.ps1               # Start all services
```

## Roadmap

| Version | Focus |
|---------|-------|
| v1      | Local Desktop AI |
| v2      | Productivity Platform |
| v3      | Hybrid Cloud |
| v4      | Mobile |
| v5      | Plugin Marketplace |
| v6      | Enterprise |
| v7      | Personal AI Operating System |

## License

Private · All rights reserved.

#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/../backend"

if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

source .venv/bin/activate

echo "Installing dependencies..."
pip install -r requirements/base.txt -r requirements/dev.txt

echo "Starting KAILA backend..."
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

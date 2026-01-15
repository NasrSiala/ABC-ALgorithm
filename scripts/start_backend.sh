#!/bin/bash

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
BACKEND_DIR="$PROJECT_ROOT/backend"

cd "$PROJECT_ROOT"

if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate || source venv/Scripts/activate

echo "Installing dependencies..."
pip install -r "$BACKEND_DIR/requirements.txt"
pip install -r "$PROJECT_ROOT/python/requirements.txt"

export PYTHONPATH="$PROJECT_ROOT:$PYTHONPATH"

echo "Starting backend server..."
uvicorn backend.app:app --host 0.0.0.0 --port 8000 --reload

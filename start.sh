#!/usr/bin/env bash
set -e

if ! docker info >/dev/null 2>&1; then
  echo "WARNING: Docker is not running. Start Docker so code submissions can execute in the sandbox."
fi

echo "Starting Local LLM Code Judge on http://localhost:8000 ..."
python -m uvicorn backend.main:app --reload --port 8000

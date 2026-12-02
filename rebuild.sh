#!/usr/bin/env bash
set -e

echo "1/3 Installing Python dependencies..."
pip install -r backend/requirements.txt

echo "2/3 Rebuilding Docker sandbox images..."
docker build -t judge-python:latest -f sandbox/Dockerfile.python sandbox
docker build -t judge-cpp:latest -f sandbox/Dockerfile.cpp sandbox
docker build -t judge-java:latest -f sandbox/Dockerfile.java sandbox

echo "3/3 Starting Local LLM Code Judge on http://localhost:8000 ..."
python -m uvicorn backend.main:app --reload --port 8000

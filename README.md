# Local LLM Code Judge

A language-agnostic (Python, C++, Java) code judge combining a **deterministic Docker sandbox** with **Qwen3.5-4B** (via Ollama) for objective grading and complexity analysis.

## 1. Prerequisites
- **Ollama** installed with `qwen3.5:4b`:
  ```bash
  ollama pull qwen3.5:4b
  ```
- **Docker** installed and running.
- **Python 3.11+**

## 2. Build the Sandbox Images
```bash
docker build -t judge-python:latest -f sandbox/Dockerfile.python sandbox
docker build -t judge-cpp:latest -f sandbox/Dockerfile.cpp sandbox
docker build -t judge-java:latest -f sandbox/Dockerfile.java sandbox
```

## 3. Run the Backend & Frontend
```bash
pip install -r backend/requirements.txt
python -m uvicorn backend.main:app --reload --port 8000
```
Open `http://localhost:8000` in your browser.

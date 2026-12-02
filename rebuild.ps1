$ErrorActionPreference = "Stop"

Write-Host "1/3 Installing Python dependencies..." -ForegroundColor Cyan
pip install -r backend/requirements.txt

Write-Host "2/3 Rebuilding Docker sandbox images..." -ForegroundColor Cyan
docker build -t judge-python:latest -f sandbox/Dockerfile.python sandbox
docker build -t judge-cpp:latest -f sandbox/Dockerfile.cpp sandbox
docker build -t judge-java:latest -f sandbox/Dockerfile.java sandbox

Write-Host "3/3 Launching app and dependencies..." -ForegroundColor Cyan
& "$PSScriptRoot\start.ps1"

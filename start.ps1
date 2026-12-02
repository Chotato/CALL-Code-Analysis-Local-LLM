$ErrorActionPreference = "Stop"

# 1. Ensure Docker Desktop is running
docker info *> $null
if ($LASTEXITCODE -ne 0) {
    $dockerExe = "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    if (Test-Path $dockerExe) {
        Write-Host "Starting Docker Desktop..." -ForegroundColor Cyan
        Start-Process $dockerExe
        for ($i = 0; $i -lt 30; $i++) {
            Start-Sleep -Seconds 2
            docker info *> $null
            if ($LASTEXITCODE -eq 0) { break }
        }
    }
    docker info *> $null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "WARNING: Docker is still not ready. Sandbox execution will fail until Docker finishes starting." -ForegroundColor Yellow
    }
}

# 2. Ensure Ollama is running
$ollamaReady = $false
try {
    Invoke-RestMethod -Uri "http://localhost:11434/api/tags" -TimeoutSec 2 *> $null
    $ollamaReady = $true
} catch {}

if (-not $ollamaReady) {
    Write-Host "Starting Ollama server in background..." -ForegroundColor Cyan
    Start-Process -WindowStyle Hidden -FilePath "ollama" -ArgumentList "serve"
    for ($i = 0; $i -lt 15; $i++) {
        Start-Sleep -Seconds 1
        try {
            Invoke-RestMethod -Uri "http://localhost:11434/api/tags" -TimeoutSec 2 *> $null
            $ollamaReady = $true
            break
        } catch {}
    }
    if (-not $ollamaReady) {
        Write-Host "WARNING: Ollama did not respond on port 11434." -ForegroundColor Yellow
    }
}

# 3. Open the frontend and start FastAPI
Write-Host "Starting Local LLM Code Judge on http://localhost:8000 ..." -ForegroundColor Cyan
Start-Process "http://localhost:8000"
python -m uvicorn backend.main:app --reload --port 8000

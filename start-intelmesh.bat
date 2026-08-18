@echo off
title IntelMesh AI Launcher
color 0A

echo ============================================
echo   Starting IntelMesh AI
echo ============================================
echo.

:: Start Ollama
echo [1/4] Starting Ollama (LLM server on port 11434)...
start "IntelMesh Ollama" cmd /k "ollama serve"
timeout /t 3 /nobreak >nul

:: Start Backend
echo [2/4] Starting Backend (FastAPI on port 8000)...
start "IntelMesh Backend" cmd /k "cd /d "%~dp0backend" && python -m uvicorn app.main:app --reload --port 8000"

:: Start Frontend
echo [3/4] Starting Frontend (Angular on port 4200)...
start "IntelMesh Frontend" cmd /k "cd /d "%~dp0frontend" && npx ng serve"

:: Wait for servers to boot, then open browser
echo [4/4] Opening browser in 12 seconds...
timeout /t 12 /nobreak >nul
start "" "http://localhost:4200"

echo.
echo Done! All servers are running in separate windows.
echo Close those windows to stop the servers.
exit

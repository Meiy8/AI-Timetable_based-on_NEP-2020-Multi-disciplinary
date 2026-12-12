@echo off
title NEP-TIME Project Launcher
echo =======================================================
echo    Starting NEP-TIME System (Backend + Frontend)
echo =======================================================

echo [1/2] Starting FastAPI Backend on http://127.0.0.1:8000...
start "NEP-TIME Backend (FastAPI)" cmd /k "cd /d "%~dp0backend" && .\venv\Scripts\activate && python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"

echo [2/2] Starting Vite Frontend on http://localhost:5173...
start "NEP-TIME Frontend (React)" cmd /k "cd /d "%~dp0frontend" && npm run dev"

echo.
echo All services launched!
echo  - Frontend:    http://localhost:5173
echo  - Backend API: http://127.0.0.1:8000/api/docs
echo.

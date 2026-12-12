# ==============================================================================
# NEP-TIME: Launch Backend & Frontend Simultaneously
# ==============================================================================

Write-Host "=============================================" -ForegroundColor Cyan
Write-Host "   Starting NEP-TIME System (Backend + Frontend) " -ForegroundColor Cyan
Write-Host "=============================================" -ForegroundColor Cyan

# 1. Start Backend in a new PowerShell window
Write-Host "[1/2] Launching FastAPI Backend on http://127.0.0.1:8000..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\backend'; .\venv\Scripts\activate; python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"

# 2. Start Frontend in a new PowerShell window
Write-Host "[2/2] Launching React Frontend on http://localhost:5173..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\frontend'; npm run dev"

Write-Host "`nAll services launched successfully!" -ForegroundColor Green
Write-Host " - Frontend:    http://localhost:5173" -ForegroundColor White
Write-Host " - Backend API: http://127.0.0.1:8000" -ForegroundColor White
Write-Host " - Swagger UI:  http://127.0.0.1:8000/api/docs`n" -ForegroundColor White

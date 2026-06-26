#!/usr/bin/env pwsh
# Launch script for Intelligent Sales Rep Assistant (PowerShell)
# Opens 2 terminals by default: Backend and Dashboard
# Optional third terminal (Vapi CLI listener) if -UseVapiListener is passed.

param(
    [switch]$UseVapiListener
)

Set-Location "d:\. AI Forge Training\IntelligentSalesRepAssistant\IntelligentSalesApp"

Write-Host "Starting Intelligent Sales Rep Assistant..." -ForegroundColor Cyan
Write-Host ""

# Terminal 1: FastAPI Backend
Write-Host "Launching Backend (FastAPI on port 8000)..." -ForegroundColor Yellow
Start-Process pwsh -ArgumentList "-NoExit", "-Command", {
    Set-Location "d:\. AI Forge Training\IntelligentSalesRepAssistant\IntelligentSalesApp"
    .\venv\Scripts\Activate.ps1
    python -m uvicorn main:app --reload --port 8000
}

Start-Sleep -Seconds 3

# Terminal 2: Streamlit Dashboard
Write-Host "Launching Streamlit Dashboard..." -ForegroundColor Yellow
Start-Process pwsh -ArgumentList "-NoExit", "-Command", {
    Set-Location "d:\. AI Forge Training\IntelligentSalesRepAssistant\IntelligentSalesApp"
    .\venv\Scripts\Activate.ps1
    python -m streamlit run dashboard.py
}

if ($UseVapiListener) {
    Start-Sleep -Seconds 2
    Write-Host "Launching optional Vapi CLI Listener..." -ForegroundColor Yellow
    Start-Process pwsh -ArgumentList "-NoExit", "-Command", {
        vapi listen --forward-to http://localhost:8000/api/vapi/webhook
    }
}

Start-Sleep -Seconds 3

Write-Host ""
Write-Host "============================================" -ForegroundColor Green
Write-Host "All services started!" -ForegroundColor Green
Write-Host ""
Write-Host "Backend:       http://127.0.0.1:8000" -ForegroundColor Cyan
Write-Host "Dashboard:     http://localhost:8501" -ForegroundColor Cyan
Write-Host "Webhook URL:   https://spouse-passion-dispatch-substances.trycloudflare.com/api/vapi/webhook" -ForegroundColor Cyan
if ($UseVapiListener) {
    Write-Host "Vapi CLI:      Listening in extra terminal" -ForegroundColor Cyan
}
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Open Vapi dashboard" -ForegroundColor Gray
Write-Host "2. Set webhook URL to Cloudflare endpoint above" -ForegroundColor Gray
Write-Host "3. Trigger call from Vapi or Demo Control Center page" -ForegroundColor Gray
Write-Host "4. Refresh dashboard at http://localhost:8501" -ForegroundColor Gray
Write-Host "============================================" -ForegroundColor Green

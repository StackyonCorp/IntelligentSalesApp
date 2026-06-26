@echo off
REM Launch script for Intelligent Sales Rep Assistant (Windows)
REM Opens 2 terminals by default: Backend and Dashboard
REM Optional Vapi listener: set USE_VAPI_LISTENER=true before running.

cd /d "d:\. AI Forge Training\IntelligentSalesRepAssistant\IntelligentSalesApp"

echo Starting Intelligent Sales Rep Assistant...
echo.

REM Terminal 1: FastAPI Backend
start "Backend (FastAPI)" cmd /k "call .\venv\Scripts\activate.bat && python -m uvicorn main:app --reload --port 8000"

REM Wait 3 seconds for backend to start
timeout /t 3 /nobreak

REM Terminal 2: Streamlit Dashboard
start "Streamlit Dashboard" cmd /k "call .\venv\Scripts\activate.bat && python -m streamlit run dashboard.py"

if /I "%USE_VAPI_LISTENER%"=="true" (
	timeout /t 2 /nobreak
	start "Vapi CLI Listener" cmd /k "vapi listen --forward-to http://localhost:8000/api/vapi/webhook"
)

REM Wait 3 seconds for Streamlit to start
timeout /t 3 /nobreak

echo.
echo ============================================
echo All services started!
echo.
echo Backend:       http://127.0.0.1:8000
echo Dashboard:     http://localhost:8501
echo Webhook URL:   https://spouse-passion-dispatch-substances.trycloudflare.com/api/vapi/webhook
if /I "%USE_VAPI_LISTENER%"=="true" echo Vapi CLI:      Listening in extra terminal
echo.
echo Next steps:
echo 1. Open Vapi dashboard
echo 2. Set webhook URL to Cloudflare endpoint above
echo 3. Trigger call from Vapi or Demo Control Center page
echo 4. Refresh dashboard at http://localhost:8501
echo ============================================

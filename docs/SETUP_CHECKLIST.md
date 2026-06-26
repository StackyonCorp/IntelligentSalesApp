# Setup Checklist & Validation

Use this checklist before running test calls to ensure all components are configured correctly.

## Pre-Launch Checklist

### Environment & Dependencies

- [ ] Python 3.10+ installed (`python --version`)
- [ ] Virtual environment created at `./venv/`
- [ ] Dependencies installed (`pip list | grep -E "fastapi|streamlit|pydantic|httpx"`)
- [ ] Vapi CLI installed (`vapi --version`)

### Airtable Configuration

- [ ] Airtable base created named "Intelligent Sales Assistant"
- [ ] Airtable table created named "SalesCalls"
- [ ] All 7 fields created with correct types:
  - [ ] `Call_ID` (Single line text, primary)
  - [ ] `Prospect_Name` (Single line text)
  - [ ] `Transcript` (Long text)
  - [ ] `Recording_URL` (URL)
  - [ ] `Upsell_Detected` (Checkbox)
  - [ ] `Email_Draft` (Long text)
  - [ ] `Coach_Score` (Number, integer)
- [ ] API token created with `data.records:read` and `data.records:write` scopes
- [ ] `.env` filled with real Airtable values:
  - [ ] `AIRTABLE_API_KEY` starts with `pat`
  - [ ] `AIRTABLE_BASE_ID` starts with `app`
  - [ ] `AIRTABLE_TABLE_NAME=SalesCalls`
- [ ] `.streamlit/secrets.toml` filled with matching token and base values

### Vapi Assistant Configuration

- [ ] Vapi account created and API key obtained
- [ ] `Intelligent Sales Rep` assistant created in Vapi dashboard
- [ ] Model selected (GPT-4o or Claude 3.5 Sonnet)
- [ ] System prompt set (see [VAPI_SETUP_AND_PROMPTS.md](VAPI_SETUP_AND_PROMPTS.md#2-system-prompt-recommended))
- [ ] Structured output schema configured (see [VAPI_SETUP_AND_PROMPTS.md](VAPI_SETUP_AND_PROMPTS.md#3-structured-output-schema))
- [ ] First message configured
- [ ] Assistant published

### Backend Validation

Run this command to verify FastAPI is working:

```powershell
.\venv\Scripts\python -m uvicorn main:app --port 8000
```

Check for:
- [ ] No import errors
- [ ] "Application startup complete"
- [ ] "Uvicorn running on http://127.0.0.1:8000"

Test health endpoint:

```powershell
Invoke-RestMethod -Method Get -Uri http://127.0.0.1:8000/health
```

Expected response:
```json
{"status":"healthy"}
```

### Local Webhook Test

With backend running, send a test webhook (see [QUICK_REFERENCE_LOCAL_SETUP.md](QUICK_REFERENCE_LOCAL_SETUP.md#local-testing-no-vapi-account-needed)):

```powershell
$body = @{
  message = @{
    type = "end-of-call-report"
    call = @{ id = "validation-test-001" }
    transcript = "Test"
    recordingUrl = "https://example.com/test.mp3"
    analysis = @{
      structuredData = @{
        prospect_name = "Test"
        upsell_detected = $true
        email_draft = "Test"
        coach_score = 5
      }
    }
  }
} | ConvertTo-Json -Depth 8

Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/vapi/webhook -ContentType "application/json" -Body $body
```

Check for:
- [ ] Endpoint returns `{"status":"ok"}`
- [ ] Backend logs show "Airtable sync succeeded"
- [ ] New row appears in Airtable table

### Dashboard Validation

With backend and Airtable working, test dashboard:

```powershell
.\venv\Scripts\python -m streamlit run dashboard.py
```

Check for:
- [ ] Dashboard starts at `http://localhost:8501`
- [ ] "Intelligent Sales Rep Assistant" title loads
- [ ] Metrics show "Total Calls" and "Total Upsells"
- [ ] Data from local webhook test appears in table
- [ ] Expander shows transcript, email draft, coach score

### Vapi CLI & Event Routing

Install and test Vapi CLI:

```powershell
npm install -g @vapi-ai/sdk
vapi --version
```

Test local forwarding:

```powershell
vapi listen --forward-to http://localhost:8000/api/vapi/webhook
```

Check for:
- [ ] CLI starts without errors
- [ ] Shows "Listening for Vapi events"
- [ ] Shows "Forwarding to: http://localhost:8000/api/vapi/webhook"

## Launch Command

Once all checkboxes are ticked, use the one-click launcher:

**Windows Batch:**
```powershell
.\start_all.bat
```

**PowerShell:**
```powershell
.\start_all.ps1
```

This opens 3 terminals for Backend, Vapi CLI, and Dashboard.

## Validate Full E2E Flow

1. All 3 terminals running (use launcher above)
2. Open Vapi dashboard
3. Initiate a test call to a verified number
4. Check Terminal 2 (Vapi CLI) for webhook receipt
5. Check Terminal 1 (Backend) for "Airtable sync succeeded"
6. Check Airtable for new row
7. Refresh Streamlit at `http://localhost:8501`
8. Confirm row appears with all fields

## Troubleshooting Reference

See [docs/END_TO_END_RUNBOOK.md](END_TO_END_RUNBOOK.md#8-troubleshooting) for common issues and fixes.

# Quick Reference: Office Network Setup (No External Tunneling)

This is the fastest path to a working system in your restricted network environment.

## Prerequisites Checklist

- ✅ FastAPI backend running on `http://localhost:8000`
- ✅ Streamlit dashboard running on `http://localhost:8501`
- ✅ Vapi CLI installed
- ✅ Airtable credentials in `.env` and `.streamlit/secrets.toml`
- ✅ Vapi account with API key

## 5-Step Local Workflow

### Step 1: Start Backend (Terminal 1)

```powershell
cd "d:\. AI Forge Training\IntelligentSalesRepAssistant\IntelligentSalesApp"
.\venv\Scripts\Activate.ps1
python -m uvicorn main:app --reload --port 8000
```

Wait for:

```
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000
```

### Step 2: Start Vapi CLI Listener (Terminal 2)

```powershell
vapi listen --forward-to http://localhost:8000/api/vapi/webhook
```

Wait for:

```
Listening for Vapi events...
Forwarding to: http://localhost:8000/api/vapi/webhook
```

### Step 3: Start Streamlit Dashboard (Terminal 3)

```powershell
cd "d:\. AI Forge Training\IntelligentSalesRepAssistant\IntelligentSalesApp"
.\venv\Scripts\Activate.ps1
python -m streamlit run dashboard.py
```

Wait for:

```
Local URL: http://localhost:8501
```

### Step 4: Configure Vapi Assistant (Browser)

1. Open Vapi dashboard.
2. Create or edit `Intelligent Sales Rep` assistant.
3. Set **System Prompt** (see [VAPI_SETUP_AND_PROMPTS.md](VAPI_SETUP_AND_PROMPTS.md#2-system-prompt-recommended)).
4. Set **Structured Output Schema** (see [VAPI_SETUP_AND_PROMPTS.md](VAPI_SETUP_AND_PROMPTS.md#3-structured-output-schema)).
5. **Server Settings**: Leave empty (CLI will route events).
6. Save and publish.

### Step 5: Test End-to-End

1. In Vapi dashboard, initiate a test outbound call.
2. Confirm in **Terminal 2** that webhook event was received:

```
[timestamp] Received end-of-call-report
Forwarding to http://localhost:8000/api/vapi/webhook
```

3. Confirm in **Terminal 1** that Airtable sync succeeded:

```
INFO:httpx:HTTP Request: POST https://api.airtable.com/...
INFO:main:Airtable sync succeeded for call_id=...
```

4. Check Airtable—new row should appear.
5. Refresh Streamlit at `http://localhost:8501`—call should appear in table and expander.

## Troubleshooting Quick Fixes

| Issue | Fix |
|-------|-----|
| "vapi: command not found" | Install: `npm install -g @vapi-ai/sdk` |
| Vapi CLI shows "Forwarding failed" | Ensure backend running: Check Terminal 1 says "Uvicorn running" |
| Airtable 401 error | Check `.env`: API_KEY, BASE_ID, TABLE_NAME correct |
| Dashboard shows no data | Refresh page; check secrets.toml base_id and table_id match |
| Call not triggering webhook | Confirm Vapi assistant published; check it's the selected assistant in test call |

## Local Testing (No Vapi Account Needed)

To verify backend/Airtable without a real Vapi call:

```powershell
$body = @{
  message = @{
    type = "end-of-call-report"
    call = @{ id = "local-test-001" }
    transcript = "Test transcript"
    recordingUrl = "https://example.com/test.mp3"
    analysis = @{
      structuredData = @{
        prospect_name = "Test Prospect"
        upsell_detected = $true
        email_draft = "Test follow-up"
        coach_score = 7
      }
    }
  }
} | ConvertTo-Json -Depth 8

Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/vapi/webhook -ContentType "application/json" -Body $body
```

Check Airtable and Streamlit for new row.

## Why This Works in Restricted Networks

- ✅ No external services (no ngrok)
- ✅ No firewall exceptions needed
- ✅ Vapi CLI uses authenticated outbound connection to Vapi servers
- ✅ Webhook forwarding happens locally at CLI level
- ✅ Your backend never leaves your machine

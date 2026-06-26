# End-to-End Runbook

This runbook executes and validates the complete workflow:
Vapi Call -> FastAPI Webhook -> Airtable Row -> Streamlit Dashboard.

## 1. Install Dependencies

From project root:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 2. Configure Secrets

1. Fill `.env` with backend Airtable config.
2. Fill `.streamlit/secrets.toml` with Streamlit Airtable config.

## 3. Start Backend

```powershell
.\venv\Scripts\python -m uvicorn main:app --reload --port 8000
```

Health check:

```powershell
Invoke-RestMethod -Method Get -Uri http://127.0.0.1:8000/health
```

Expected:

```json
{"status":"healthy"}
```

## 4. Expose Backend to Vapi

### Option A: Cloudflare Tunnel (Your Current Setup)

Run Cloudflare tunnel in a new terminal:

```powershell
cloudflared tunnel --url http://localhost:8000
```

Set Vapi webhook URL to:

- `https://spouse-passion-dispatch-substances.trycloudflare.com/api/vapi/webhook`

### Option B: Vapi CLI Local Forwarding (Recommended for Office Networks)

In a new terminal:

```powershell
vapi listen --forward-to http://localhost:8000/api/vapi/webhook
```

Keep this terminal open. No URL configuration needed in Vapi dashboard.

For detailed setup, see [docs/VAPI_CLI_LOCAL_FORWARDING.md](docs/VAPI_CLI_LOCAL_FORWARDING.md).

### Option C: ngrok External Tunnel

If external tunneling is permitted:

```powershell
ngrok http 8000
```

Copy HTTPS URL and append `/api/vapi/webhook`.

Example:

`https://abc123.ngrok-free.app/api/vapi/webhook`

Paste this URL in Vapi server/webhook settings.

## 5. Start Dashboard

In a new terminal:

```powershell
.\venv\Scripts\python -m streamlit run dashboard.py
```

Open browser URL shown by Streamlit (usually `http://localhost:8501`).

## 6. Local Webhook Contract Test (No Vapi Required)

```powershell
$body = @{
  message = @{
    type = "end-of-call-report"
    call = @{ id = "test-call-001" }
    transcript = "Prospect asked for enterprise pricing details."
    recordingUrl = "https://example.com/test-recording.mp3"
    analysis = @{
      structuredData = @{
        prospect_name = "Taylor Morgan"
        upsell_detected = $true
        email_draft = "Hi Taylor, thanks for your time..."
        coach_score = 9
      }
    }
  }
} | ConvertTo-Json -Depth 8

Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/vapi/webhook -ContentType "application/json" -Body $body
```

Expected immediate response:

```json
{"status":"ok"}
```

Then confirm a new row in Airtable.

## 7. Full E2E Validation Steps

1. Trigger outbound test call in Vapi.
2. Confirm FastAPI logs show webhook received.
3. Confirm Airtable row inserted with all 7 schema fields.
4. Refresh Streamlit page.
5. Confirm table row appears and expander shows:

- Transcript
- Email draft
- Coach score
- Playable audio from Recording_URL

## 8. Troubleshooting

- 404 from Airtable API:
  - Base ID or table name incorrect in `.env`
- 401 from Airtable API:
  - Invalid token or missing scopes
- Dashboard fails to load data:
  - Check `.streamlit/secrets.toml` keys and token
- Vapi does not hit webhook:
  - Check ngrok URL, assistant server URL, and event type configuration

## 9. Production Hardening (Next)

- Move ngrok to stable ingress (cloud load balancer).
- Add webhook signature verification if enabled in Vapi.
- Add retry queue for transient Airtable failures.
- Persist logs and metrics for auditing.

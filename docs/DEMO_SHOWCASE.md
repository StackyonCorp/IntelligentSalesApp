# Demo Showcase Guide

This guide gives you a reliable end-to-end demo flow for stakeholders.

## Goal

Demonstrate the full pipeline:

1. Vapi call event
2. FastAPI webhook reception
3. Airtable CRM update
4. Multipage Streamlit analytics and coaching views

## Prerequisites

- Backend running at `http://127.0.0.1:8000`
- Streamlit running at `http://localhost:8501`
- Cloudflare webhook URL configured in Vapi:
  - `https://spouse-passion-dispatch-substances.trycloudflare.com/api/vapi/webhook`
- Airtable credentials configured in `.env` and `.streamlit/secrets.toml`

## Quick Launch

PowerShell:

```powershell
.\start_all.ps1
```

Optional with Vapi listener terminal:

```powershell
.\start_all.ps1 -UseVapiListener
```

Batch:

```powershell
.\start_all.bat
```

## Demo Script (7-10 minutes)

### Part 1: Executive Overview (1 min)

1. Open `http://localhost:8501`.
2. Keep role as Sales Manager.
3. Highlight KPI row and pipeline/coaching charts.

### Part 2: Contacts 360 (2 min)

1. Open **Contacts 360** page.
2. Select a contact.
3. Show latest transcript, email draft, recording, and priority.

### Part 3: Deals Board (2 min)

1. Open **Deals Board** page.
2. Show stages Discovery -> Qualified -> Proposal -> Closed Won.
3. Explain role switch to Sales Rep for action-oriented focus.

### Part 4: Live Event Ingestion (2 min)

1. Open **Demo Control Center**.
2. In Webhook Simulation, click **Send Demo Webhook Event**.
3. Show success message.
4. Go back to Executive Overview and show metric/count increase.

### Part 5: Real Phone Call Trigger (2-3 min)

1. In **Demo Control Center**, fill:
   - Vapi API Key
   - Assistant ID
   - Customer Phone Number (E.164)
   - Optional phone number ID
2. Click **Trigger Real Outbound Call**.
3. After call completion, show new record in Streamlit and Airtable.

## Talking Points by Feature

- Call Transcription Feature:
  - Transcript captured and surfaced in Call Intelligence + Contacts 360.
- CRM Automation Feature:
  - Webhook maps structured data to Airtable fields.
- Opportunity Spotting Feature:
  - Upsell detection flows into KPIs and deals stage logic.
- Email Generation Feature:
  - Generated follow-up draft displayed per call/contact.
- Sales Coach Feature:
  - Coach score drives rep action queue and manager coaching insights.

## Troubleshooting During Demo

- If webhook browser page shows Method Not Allowed:
  - This is expected for GET. Webhook accepts POST only.
- If no new record appears:
  - Check backend logs for POST /api/vapi/webhook.
  - Verify Cloudflare URL is active.
  - Verify Vapi server URL points to webhook path.
- If audio fails:
  - Some placeholder sample URLs are not resolvable; real Vapi recording URLs will play.

## Recommended Closing

Summarize that one call now drives:

- Automated CRM write-back
- Opportunity intelligence
- Follow-up draft generation
- Coaching analytics
- Contact and deal progression visibility

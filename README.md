# Intelligent Sales Rep Assistant

An end-to-end MVP for automated sales call logging:
Vapi voice calls -> FastAPI webhook -> Airtable logging -> Streamlit dashboard.

## Multipage App

The Streamlit app now uses true multipage navigation with role-based views:

- Executive Overview
- Contacts 360
- Deals Board
- Call Intelligence
- Demo Control Center

Role switch (Sales Rep / Sales Manager) is available in the sidebar and changes what each page emphasizes.

## Architecture

- Vapi (voice + structured extraction)
- FastAPI (`/api/vapi/webhook`)
- Airtable (single table storage)
- Streamlit dashboard

## Data Model (Implemented)

- `Call_ID` (String, primary)
- `Prospect_Name` (String)
- `Transcript` (Long text)
- `Recording_URL` (URL)
- `Upsell_Detected` (Boolean)
- `Email_Draft` (Long text)
- `Coach_Score` (Integer)

## Quick Start

### 1. Install Dependencies

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Configure Secrets

- Copy `.env.example` to `.env` and fill Airtable values.
- Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and fill Airtable values.

### 3. Start Backend

```powershell
.\venv\Scripts\python -m uvicorn main:app --reload --port 8000
```

### 4. Expose to Vapi (Choose One)

**Option A: Cloudflare Tunnel (Current Setup)**

```powershell
cloudflared tunnel --url http://localhost:8000
```

Set Vapi webhook URL to:

- `https://spouse-passion-dispatch-substances.trycloudflare.com/api/vapi/webhook`

**Option B: Vapi CLI Local Forwarding (Recommended for Restricted Networks)**

```powershell
vapi listen --forward-to http://localhost:8000/api/vapi/webhook
```

See [docs/VAPI_CLI_LOCAL_FORWARDING.md](docs/VAPI_CLI_LOCAL_FORWARDING.md).

**Option C: ngrok (If External Tunneling Allowed)**

```powershell
ngrok http 8000
```

### 5. Start Dashboard (New Terminal)

```powershell
.\venv\Scripts\python -m streamlit run dashboard.py
```

Open browser to `http://localhost:8501`.

### 6. Demo a Real End-to-End Flow

1. Open the **Demo Control Center** page in Streamlit.
2. Use **Webhook Simulation** to inject a full call event and verify Airtable + dashboard updates.
3. Use **Real Vapi Outbound Call Trigger** with your Vapi API key, assistant ID, and a real E.164 phone number.
4. Confirm the completed call appears back in Airtable and all dashboard pages.

Cloudflare webhook endpoint for Vapi:

- `https://spouse-passion-dispatch-substances.trycloudflare.com/api/vapi/webhook`

## Detailed Setup Docs

- **Airtable**: [docs/AIRTABLE_SETUP.md](docs/AIRTABLE_SETUP.md)
- **Vapi Setup & Prompts**: [docs/VAPI_SETUP_AND_PROMPTS.md](docs/VAPI_SETUP_AND_PROMPTS.md)
- **Vapi CLI Local Forwarding**: [docs/VAPI_CLI_LOCAL_FORWARDING.md](docs/VAPI_CLI_LOCAL_FORWARDING.md)
- **Full End-to-End Runbook**: [docs/END_TO_END_RUNBOOK.md](docs/END_TO_END_RUNBOOK.md)
- **Demo Showcase Guide**: [docs/DEMO_SHOWCASE.md](docs/DEMO_SHOWCASE.md)

## Notes

- Webhook returns HTTP 200 immediately, then processes asynchronously.
- Airtable inserts are sent as `{ "fields": { ... } }`.
- Backend includes throttling for Airtable 5 req/s rate limit.
- Works with Cloudflare webhook routing and optional Vapi CLI forwarding.


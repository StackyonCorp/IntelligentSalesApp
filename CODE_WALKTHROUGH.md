# CODE_WALKTHROUGH.md — Complete Application Walkthrough

This document provides a detailed code walkthrough of the **Intelligent Sales Rep Assistant** —
explaining every file, method, service, package, and data flow for someone reviewing or
onboarding to this codebase.

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Data Flow](#data-flow)
3. [Backend Structure](#backend-structure)
4. [Frontend Structure](#frontend-structure)
5. [Airtable CRM Schema](#airtable-crm-schema)
6. [API Reference](#api-reference)
7. [Services Deep Dive](#services-deep-dive)
8. [External Integrations](#external-integrations)
9. [Packages & Dependencies](#packages--dependencies)
10. [Configuration](#configuration)
11. [Running the Application](#running-the-application)
12. [File Map Summary](#file-map-summary)

---

## Architecture Overview

```
┌────────────────────┐     ┌──────────────────────────┐     ┌──────────────────┐
│   Vapi AI Voice    │────▶│  FastAPI Webhook Backend  │────▶│  Airtable CRM    │
│   (Outbound Call)  │◀────│  (port 8000)             │◀────│  REST API        │
└────────────────────┘     └──────────────┬───────────┘     └──────────────────┘
                                          │
                           ┌──────────────▼───────────┐
                           │  Cloudflare Tunnel        │
                           │  (Public HTTPS → :8000)  │
                           └──────────────┬───────────┘
                                          │
                           ┌──────────────▼───────────┐
                           │  Streamlit Dashboard      │
                           │  (port 8501)              │
                           │                           │
                           │  ┌───────────────────┐   │
                           │  │ Executive Overview │   │
                           │  │ Contacts 360       │   │
                           │  │ Deals Board        │   │
                           │  │ Call Intelligence  │   │
                           │  │ Demo Control Ctr   │   │
                           │  └───────────────────┘   │
                           └──────────────────────────┘
```

**Flow:** Vapi Call → Cloudflare Tunnel → FastAPI Webhook → Airtable CRM → Streamlit Dashboard

---

## Data Flow

### 1. Outbound Call Triggered

```
Demo Control Center (Streamlit)
  → POST https://api.vapi.ai/call  (Vapi API)
  → Vapi dials customer phone number
  → AI sales rep (Alex) conducts call
```

### 2. Webhook Delivery

```
Vapi sends end-of-call-report
  → POST https://<cloudflare-url>/api/vapi/webhook
  → Cloudflare Tunnel forwards to http://localhost:8000/api/vapi/webhook
  → FastAPI returns HTTP 200 immediately
  → Background task starts: process_end_of_call_report()
```

### 3. Sequential AI Pipeline Processing

```
Vapi end-of-call-report payload
  → Step 1: Transcript  — message.transcript extracted
  → Step 2: CRM fields  — message.analysis.structuredData parsed
  → Step 3: Upsell flag — structuredData.upsell_detected coerced to bool
  → Step 4: Email draft — structuredData.email_draft extracted
  → Step 5: Coach score — structuredData.coach_score coerced to int
  → sync_to_airtable() — POST {"fields": {...}} to Airtable REST API
```

### 4. Dashboard Reads

```
Streamlit page loads
  → load_records() → AirtableConnection.query()
  → normalize_calls() applies Pipeline_Stage computation
  → apply_filters() narrows by search / upsell / coach score
  → Role view (Sales Rep / Sales Manager) controls visible data
  → st_autorefresh() polls every 15 seconds
```

### 5. Webhook Simulation (Demo)

```
Demo Control Center form submit
  → send_test_call_event()
  → POST fake end-of-call-report to webhook URL
  → Same processing pipeline as a real Vapi call
  → st.cache_data.clear() + st.rerun() refreshes dashboard
```

---

## Backend Structure

### `main.py` — Entry Point

The FastAPI application. Receives Vapi webhooks, parses structured call data, and syncs to Airtable.

**Key elements:**
- Creates FastAPI app with title `"Vapi to Airtable Webhook"`
- Loads environment variables via `python-dotenv`
- Registers two routes: `POST /api/vapi/webhook` and `GET /health`
- Uses `BackgroundTasks` so HTTP 200 is returned to Vapi before Airtable sync runs

**Routes registered:**

| Method | Path | Handler | Purpose |
|--------|------|---------|---------|
| POST | `/api/vapi/webhook` | `vapi_webhook()` | Receive Vapi end-of-call-report |
| GET | `/health` | `health_check()` | Liveness probe |

---

### `main.py` — Pydantic Models

| Class | Purpose |
|-------|---------|
| `VapiCallModel` | Parses `message.call` — extracts `id` |
| `VapiAnalysisModel` | Parses `message.analysis` — holds `structuredData` dict |
| `VapiMessageModel` | Top-level message envelope (`type`, `call`, `transcript`, `recordingUrl`, `analysis`) |
| `VapiWebhookPayload` | Root payload model — wraps `VapiMessageModel` |

All models use `ConfigDict(extra="allow")` so unexpected Vapi fields are silently ignored.

---

### `main.py` — Functions

| Function | Signature | Purpose |
|----------|-----------|---------|
| `_coerce_bool` | `(value: Any) → bool` | Safely coerce string/int/bool to Python bool |
| `_coerce_int` | `(value: Any, default: int) → int` | Safely coerce value to int with fallback |
| `parse_end_of_call_report` | `(payload: dict) → dict` | Extract all 7 CRM fields from raw webhook payload |
| `_respect_airtable_rate_limit` | `async () → None` | Enforce 0.21s minimum between Airtable POSTs |
| `sync_to_airtable` | `async (parsed_data: dict) → None` | POST `{"fields": {...}}` to Airtable REST API |
| `process_end_of_call_report` | `async (payload_dict: dict) → None` | Orchestrator: parse → sync |
| `vapi_webhook` | `async (payload, background_tasks) → dict` | Route handler — returns 200, queues background task |
| `health_check` | `() → dict` | Returns `{"status": "healthy"}` |

**`parse_end_of_call_report` extraction map:**

| CRM Field | Source Path | Fallback |
|-----------|-------------|---------|
| `Call_ID` | `message.call.id` | `fallback-{uuid4()}` |
| `Prospect_Name` | `message.analysis.structuredData.prospect_name` | `"Unknown"` |
| `Transcript` | `message.transcript` | `""` |
| `Recording_URL` | `message.recordingUrl` | `""` |
| `Upsell_Detected` | `message.analysis.structuredData.upsell_detected` | `False` |
| `Email_Draft` | `message.analysis.structuredData.email_draft` | `""` |
| `Coach_Score` | `message.analysis.structuredData.coach_score` | `0` |

**Rate limiting pattern:**

```python
MIN_AIRTABLE_INTERVAL_SECONDS = 0.21
_airtable_lock = asyncio.Lock()

async with _airtable_lock:
    wait_for = MIN_AIRTABLE_INTERVAL_SECONDS - (now - _last_airtable_post_ts)
    if wait_for > 0:
        await asyncio.sleep(wait_for)
```

---

## Frontend Structure

The frontend is a **Streamlit multipage application**. Entry point is `dashboard.py`.
All pages share utilities from `sales_dashboard/common.py`.

---

### `dashboard.py` — Executive Overview (Home)

The landing page. Displays company-wide KPIs, pipeline health, and coaching distribution.

**Key elements:**
- Calls `load_filtered_calls()` to get normalized, filtered Airtable data
- Shows 5 KPI metric tiles: Total Calls, Upsell Rate, Avg Coach Score, Email Drafted, Coaching Complete
- Bar chart: Pipeline Stage distribution
- Bar chart: Coach Score distribution (binned)
- Role-specific section:
  - **Sales Manager** → "Manager Insights" data table (all calls)
  - **Sales Rep** → "Action Queue" showing calls below score 8

---

### `pages/1_Contacts_360.py` — Contacts 360

Per-contact aggregated view across all their calls.

**Key elements:**
- Calls `build_contacts_360()` to group calls by `Prospect_Name`
- Sidebar contact selector dropdown
- 5 KPI tiles per contact: Total Calls, Upsells, Avg Score, Best Score, Priority
- Latest Transcript, Latest Email Draft, Recording player (if URL present)
- Full contacts snapshot table at bottom
- Role filter: Manager sees all contacts; Rep sees High/Medium priority only

---

### `pages/2_Deals_Board.py` — Deals Board

Kanban-style pipeline board showing deals classified into 4 stages.

**Key elements:**
- Calls `build_deals_board()` to classify each prospect into a deal stage
- Stage classification logic:

| Condition | Stage |
|-----------|-------|
| Upsell flagged AND avg score ≥ 8 | Closed Won |
| Upsell flagged | Proposal |
| 2+ calls with prospect | Qualified |
| Default | Discovery |

- Stage distribution bar chart
- 4-column kanban layout (Discovery / Qualified / Proposal / Closed Won)
- Each card shows: Deal name, Calls count, Coach Score, Email Draft snippet
- Rep view filters to Qualified / Proposal / Closed Won only

---

### `pages/3_Call_Intelligence.py` — Call Intelligence

Per-call sequential pipeline view showing all 5 AI features for each call.

**Key elements:**
- For every call record, renders a `st.expander` with 5 bordered pipeline steps:

| Step | Feature | Content |
|------|---------|---------|
| Step 1 | Call Transcription | Full transcript text + audio player if recording URL present |
| Step 2 | CRM Automation | 3 metric tiles: Prospect Name, Call ID, Pipeline Stage |
| Step 3 | Opportunity Spotting | Green success card if upsell detected, else info card |
| Step 4 | Email Generation | Non-editable text area with full email draft |
| Step 5 | Sales Coach | Score metric + color-coded feedback (🏆 ≥8 / ⚡ 6-7 / 💡 4-5 / ❌ <4) |

- Each step badge: ✅ (data present) or ⏳ (pending)
- Role-specific top section:
  - **Sales Manager** → Team Coaching Snapshot table (grouped by prospect)
  - **Sales Rep** → Info showing count of calls below score 8

---

### `pages/4_Demo_Control_Center.py` — Demo Control Center

End-to-end demo controls and system architecture display.

**Key elements:**
- **Pipeline Architecture** — 5 visual cards at top: 📞 Transcription → 🗂️ CRM → 💰 Opportunity → ✉️ Email → 🏆 Coach
- **Section A — Webhook Simulation** — form to POST a fake `end-of-call-report` and watch the dashboard update live
- **Section B — Real Vapi Outbound Call** — form to trigger a real phone call via `POST https://api.vapi.ai/call`
- **Section C — Raw Payload** — text area for advanced/custom Vapi API payloads
- Pre-fills Cloudflare webhook URL as default
- On successful webhook: calls `st.cache_data.clear()` then `st.rerun()`

---

### `sales_dashboard/common.py` — Shared Utilities

Central module imported by all pages. Manages page config, sidebar, data loading, and transformations.

**Functions:**

| Function | Signature | Purpose |
|----------|-----------|---------|
| `init_page` | `(page_title, caption) → None` | Sets `st.set_page_config`, renders title + caption |
| `render_page_links` | `() → None` | Renders sidebar nav links to all 5 pages |
| `to_bool` | `(value: object) → bool` | Safely coerce string/int/bool → Python bool |
| `to_int` | `(value: object, default: int) → int` | Safely coerce value → int with fallback |
| `compute_call_stage` | `(row: pd.Series) → str` | Compute pipeline stage from row data |
| `load_records` | `(base_id, table_id) → pd.DataFrame` | Cached Airtable fetch (ttl=10s) |
| `normalize_calls` | `(df: pd.DataFrame) → pd.DataFrame` | Ensure all 7 columns, coerce types, add Pipeline_Stage |
| `build_contacts_360` | `(df: pd.DataFrame) → pd.DataFrame` | Group by prospect, aggregate metrics + priority |
| `build_deals_board` | `(df: pd.DataFrame) → pd.DataFrame` | Classify prospects into Discovery/Qualified/Proposal/Closed Won |
| `apply_filters` | `(df, search_term, only_upsells, min_coach) → pd.DataFrame` | Apply sidebar filters to dataframe |
| `ensure_filters` | `() → tuple` | Render sidebar controls, return filter values |
| `load_filtered_calls` | `() → tuple[pd.DataFrame, str]` | Full data load pipeline: fetch → normalize → filter |
| `render_role_hint` | `(role: str) → None` | Show role badge (Rep vs Manager) |
| `send_test_call_event` | `(webhook_url, prospect_name, ...) → tuple[bool, str]` | POST fake webhook payload for demo |
| `trigger_vapi_outbound_call` | `(api_key, assistant_id, ...) → tuple[bool, str]` | POST to Vapi API to start real outbound call |
| `trigger_vapi_raw_payload` | `(api_key, raw_json) → tuple[bool, str]` | POST custom payload to Vapi API |
| `get_default_vapi_api_key` | `() → str` | Read `VAPI_API_KEY` from environment |

**`compute_call_stage` pipeline logic:**

```
Coach_Score > 0          → "Coaching Complete"
Email_Draft present      → "Email Drafted"
Upsell_Detected = True   → "Opportunity Flagged"
Call_ID + Prospect_Name  → "CRM Updated"
Transcript present       → "Transcribed"
(default)                → "Received"
```

---

## Airtable CRM Schema

**Base ID:** `apprC55ykztX82Gbw`
**Table:** `SalesCalls`

| Field | Type | Description |
|-------|------|-------------|
| `Call_ID` | Text | Vapi call UUID (or `fallback-{uuid4()}`) |
| `Prospect_Name` | Text | Extracted from Vapi structuredData |
| `Transcript` | Long Text | Full call transcript text |
| `Recording_URL` | URL | Vapi recording download link |
| `Upsell_Detected` | Checkbox | True if buying signal identified |
| `Email_Draft` | Long Text | AI-generated follow-up email |
| `Coach_Score` | Number | Integer 1–10 rep performance rating |

> Note: `Pipeline_Stage` is a **computed column** added at runtime by `compute_call_stage()` in `common.py` — it is NOT stored in Airtable.

---

## API Reference

### `POST /api/vapi/webhook`

Receives Vapi `end-of-call-report` events.

**Request body:** Vapi webhook JSON (see [Vapi docs](https://docs.vapi.ai/))

**Response:**
```json
{"status": "ok"}
```

Returns `HTTP 200` immediately. All Airtable processing runs in a `BackgroundTask`.

Only processes payloads where `message.type == "end-of-call-report"`. All other types return `{"status": "ok", "detail": "ignored"}`.

---

### `GET /health`

Liveness probe.

**Response:**
```json
{"status": "healthy"}
```

---

### `POST https://api.vapi.ai/call` (External)

Triggered from Demo Control Center to start a real outbound call.

**Request body:**
```json
{
  "assistantId": "your-vapi-assistant-id",
  "customer": {"number": "+15555550123"},
  "phoneNumberId": "optional-phone-number-id",
  "metadata": {"demo": "sales-tech-showcase"}
}
```

**Auth:** `Authorization: Bearer {VAPI_API_KEY}`

---

## Services Deep Dive

### Webhook Processing Pipeline

```python
# Route handler — returns 200 immediately
@app.post("/api/vapi/webhook")
async def vapi_webhook(payload: VapiWebhookPayload, background_tasks: BackgroundTasks):
    background_tasks.add_task(process_end_of_call_report, payload.model_dump())
    return {"status": "ok"}

# Background task — runs after 200 is returned
async def process_end_of_call_report(payload_dict):
    parsed_data = parse_end_of_call_report(payload_dict)  # Step 1-5 extraction
    await sync_to_airtable(parsed_data)                   # Airtable POST
```

**Why BackgroundTasks?**
Vapi imposes a short timeout on webhook acknowledgement. If the response is slow, Vapi retries.
Using `BackgroundTasks` ensures the HTTP 200 is sent within milliseconds while Airtable sync happens asynchronously.

---

### Airtable Sync Service

```python
async def sync_to_airtable(parsed_data):
    url = f"https://api.airtable.com/v0/{base_id}/{table_name}"
    headers = {"Authorization": f"Bearer {api_key}"}
    payload = {"fields": {
        "Call_ID": ...,
        "Prospect_Name": ...,
        "Transcript": ...,
        "Recording_URL": ...,
        "Upsell_Detected": ...,
        "Email_Draft": ...,
        "Coach_Score": ...,
    }}
    async with httpx.AsyncClient(timeout=20.0) as client:
        response = await client.post(url, headers=headers, json=payload)
        response.raise_for_status()
```

**Rate limiting:**
Airtable free plan allows ~5 requests/second. The `_respect_airtable_rate_limit()` function
enforces a minimum 0.21 seconds between POSTs using an `asyncio.Lock`.

---

### Data Normalization Service (`normalize_calls`)

Every raw Airtable DataFrame passes through normalization before display:

1. Ensures all 7 required columns exist (adds empty columns if missing)
2. Fills nulls with safe defaults
3. Coerces `Upsell_Detected` → bool via `to_bool()`
4. Coerces `Coach_Score` → int via `to_int()`
5. Computes `Pipeline_Stage` via `compute_call_stage()` for every row

---

### Contacts 360 Aggregation (`build_contacts_360`)

Groups all call records by `Prospect_Name` and aggregates:

| Output Column | Aggregation |
|---------------|-------------|
| `Calls` | count of Call_IDs |
| `Upsells` | sum of Upsell_Detected |
| `Avg_Coach_Score` | mean Coach_Score (rounded to 1 dp) |
| `Best_Coach_Score` | max Coach_Score |
| `Latest_Transcript` | last Transcript |
| `Latest_Email_Draft` | last Email_Draft |
| `Latest_Recording_URL` | last Recording_URL |
| `Priority` | High if Upsells>0, Medium if Avg≥6, else Low |

---

### Deals Board Classification (`build_deals_board`)

Classifies each prospect as a deal in one of four pipeline stages:

```python
def classify_stage(row):
    if row["Upsell_Flagged"] and row["Avg_Coach_Score"] >= 8:
        return "Closed Won"
    if row["Upsell_Flagged"]:
        return "Proposal"
    if row["Calls"] >= 2:
        return "Qualified"
    return "Discovery"
```

---

## External Integrations

### Vapi AI

- **Purpose:** AI-powered outbound voice calls
- **Call creation:** `POST https://api.vapi.ai/call`
- **Auth:** `Authorization: Bearer {VAPI_API_KEY}`
- **Webhook events received:** `end-of-call-report`
- **Structured data path:** `message.analysis.structuredData`
- **System prompt drives:** Discovery → CRM extraction → Opportunity spotting → Email drafting → Coach scoring (5-step sequential pipeline)
- **Structured Data Schema fields:** `prospect_name`, `upsell_detected`, `email_draft`, `coach_score`

See [docs/VAPI_SETUP_AND_PROMPTS.md](docs/VAPI_SETUP_AND_PROMPTS.md) for the complete assistant
system prompt and Structured Data Prompt to configure in the Vapi dashboard.

---

### Airtable REST API

- **Purpose:** Cloud CRM — stores and serves all call records
- **Base:** `apprC55ykztX82Gbw`, Table: `SalesCalls`
- **Write endpoint:** `POST https://api.airtable.com/v0/{baseId}/{tableName}`
- **Read:** via `st-airtable-connection` Streamlit connector
- **Auth:** `Authorization: Bearer {AIRTABLE_API_KEY}`
- **Payload format (write):** `{"fields": { ... }}` — must use this exact structure
- **Rate limit:** ~5 req/s (free plan) — enforced by `_respect_airtable_rate_limit()`

---

### Cloudflare Tunnel

- **Purpose:** Expose local FastAPI (port 8000) as a public HTTPS URL without ngrok
- **Public URL:** `https://spouse-passion-dispatch-substances.trycloudflare.com`
- **Webhook route:** `POST /api/vapi/webhook`
- **Start command:** `cloudflared tunnel --url http://localhost:8000`
- **Why not ngrok:** ngrok is blocked by office network security policies

---

## Packages & Dependencies

### Backend (`requirements.txt`)

| Package | Purpose |
|---------|---------|
| `fastapi` | Async web framework — webhook routes, dependency injection |
| `uvicorn` | ASGI server to run FastAPI |
| `pydantic` | Data validation — typed webhook payload models |
| `httpx` | Async HTTP client — Airtable API calls, Vapi API calls |
| `python-dotenv` | Load `.env` file into `os.environ` |

### Frontend (`requirements.txt` — Streamlit stack)

| Package | Purpose |
|---------|---------|
| `streamlit` | Multipage web dashboard framework |
| `streamlit-autorefresh` | Auto-refresh pages every N milliseconds |
| `st-airtable-connection` | Streamlit connection class for Airtable queries |
| `pyairtable<3` | Underlying Airtable Python client (used by st-airtable-connection) |
| `pandas` | DataFrame manipulation for all data transformations |

---

## Configuration

### `.env` (Backend)

```
AIRTABLE_API_KEY=pat1WhELfMgOuPMCG...
AIRTABLE_BASE_ID=apprC55ykztX82Gbw
AIRTABLE_TABLE_NAME=SalesCalls
VAPI_API_KEY=your-vapi-api-key
```

### `.streamlit/secrets.toml` (Streamlit)

```toml
[connections.airtable]
type = "streamlit_airtable.AirtableConnection"
personal_access_token = "pat1WhELfMgOuPMCG..."

[airtable]
base_id = "apprC55ykztX82Gbw"
table_id = "SalesCalls"
```

### `.env.example` (Template for new developers)

```
AIRTABLE_API_KEY=your_airtable_pat_here
AIRTABLE_BASE_ID=your_base_id_here
AIRTABLE_TABLE_NAME=SalesCalls
VAPI_API_KEY=your_vapi_api_key_here
```

---

## Running the Application

### Prerequisites

- Python 3.10+
- Node.js (only needed if using Vapi CLI)
- Airtable account with a `SalesCalls` base and table
- Vapi account with an assistant configured
- Cloudflare account (or any tunnel tool) for public webhook URL

---

### Start Backend

```powershell
cd "d:\. AI Forge Training\IntelligentSalesRepAssistant\IntelligentSalesApp"
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Copy .env.example to .env and fill in credentials
cp .env.example .env

# Start FastAPI
python -m uvicorn main:app --port 8000 --reload
```

Verify: `GET http://127.0.0.1:8000/health` → `{"status": "healthy"}`

---

### Start Streamlit Dashboard

```powershell
# In a new terminal (with venv activated)
streamlit run dashboard.py --server.port 8501
```

Open: `http://localhost:8501`

---

### Start Cloudflare Tunnel

```powershell
cloudflared tunnel --url http://localhost:8000
```

Copy the generated `https://*.trycloudflare.com` URL and paste it as the webhook URL in Vapi.

---

### Launch Everything at Once

```powershell
.\start_all.ps1
# or
.\start_all.bat
```

---

### Configure Vapi

1. Open [Vapi Dashboard](https://dashboard.vapi.ai)
2. Create or edit an assistant
3. Set **System Prompt** — copy from [docs/VAPI_SETUP_AND_PROMPTS.md](docs/VAPI_SETUP_AND_PROMPTS.md)
4. Set **Server URL (webhook)** → `https://<your-cloudflare-url>/api/vapi/webhook`
5. Set **Analysis Plan → Structured Data Schema** — copy JSON schema from the docs
6. Set **Analysis Plan → Structured Data Prompt** — copy the extraction prompt from the docs
7. Save and test

---

### Verify End-to-End

1. Go to `http://localhost:8501` → Demo Control Center
2. Click **Send Demo Webhook Event** — dashboard call count should increment
3. Fill in Vapi Assistant ID + your phone number → click **Trigger Real Outbound Call**
4. Answer the call — AI agent (Alex) will conduct a discovery call
5. After the call ends, watch Call Intelligence page populate all 5 pipeline steps

---

## File Map Summary

```
IntelligentSalesApp/
├── main.py                          # FastAPI webhook backend (Vapi → Airtable)
├── dashboard.py                     # Streamlit home page (Executive Overview)
├── requirements.txt                 # All Python dependencies
├── .env                             # Environment secrets (not committed)
├── .env.example                     # Template for new developers
├── start_all.ps1                    # PowerShell launch script (backend + frontend)
├── start_all.bat                    # Batch launch script alternative
│
├── pages/
│   ├── 1_Contacts_360.py            # Per-contact 360 view with drill-down
│   ├── 2_Deals_Board.py             # Kanban pipeline board (4 stages)
│   ├── 3_Call_Intelligence.py       # Per-call 5-step sequential pipeline view
│   └── 4_Demo_Control_Center.py     # Demo controls + pipeline architecture display
│
├── sales_dashboard/
│   ├── __init__.py                  # Package marker
│   └── common.py                    # Shared utilities (data loading, filters, helpers)
│
├── .streamlit/
│   └── secrets.toml                 # Streamlit Airtable connection credentials
│
├── docs/
│   └── VAPI_SETUP_AND_PROMPTS.md    # Vapi assistant system prompt + schema reference
│
├── CODE_WALKTHROUGH.md              # This document
├── README.md                        # Project overview and quick start
├── PLAN.md                          # Development roadmap
├── BRD.md                           # Business requirements document
├── SPEC.md                          # Technical specification
├── REQUIREMENTS.md                  # Functional requirements
├── DELIVERABLES.md                  # Project deliverables checklist
├── DEPENDENCIES.md                  # Dependency documentation
├── CHECKPOINTS.md                   # Development milestones
├── FINAL_SETUP_SUMMARY.md           # Final configuration summary
├── FUTURE_VISION.md                 # Planned features and roadmap
├── MVP_PREVIEW.md                   # MVP scope and preview
├── PROMPT_SEQUENCES.md              # Vapi prompt design notes
├── QUICK_START_CARD.txt             # 1-page quick reference card
└── steps.md                         # Step-by-step implementation guide
```

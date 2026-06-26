# Documentation Index

Complete guide to all documentation and setup files for the Intelligent Sales Rep Assistant.

## 🚀 Quick Start (Read First)

- **[QUICK_REFERENCE_LOCAL_SETUP.md](QUICK_REFERENCE_LOCAL_SETUP.md)** - 5-step workflow for office networks (no external tunneling)
- **[README.md](../README.md)** - Project overview and architecture

## 📋 Setup & Configuration

- **[SETUP_CHECKLIST.md](SETUP_CHECKLIST.md)** - Pre-launch validation checklist
- **[AIRTABLE_SETUP.md](AIRTABLE_SETUP.md)** - Airtable base, table, fields, and API token configuration
- **[VAPI_SETUP_AND_PROMPTS.md](VAPI_SETUP_AND_PROMPTS.md)** - Vapi assistant, system prompt, and structured output schema

## 🔌 Webhook & Networking

- **[VAPI_CLI_LOCAL_FORWARDING.md](VAPI_CLI_LOCAL_FORWARDING.md)** - **Use this for office networks** - Vapi CLI local webhook routing (no ngrok)
- **[END_TO_END_RUNBOOK.md](END_TO_END_RUNBOOK.md)** - Step-by-step launch, testing, and troubleshooting

## 🛠️ Launch Scripts

Located in project root:

- **`start_all.bat`** - One-click launcher (Windows Batch)
- **`start_all.ps1`** - One-click launcher (PowerShell)

## 📁 File Structure

```
IntelligentSalesApp/
├── main.py                          # FastAPI backend
├── dashboard.py                     # Streamlit frontend
├── requirements.txt                 # Python dependencies
├── .env                             # Backend secrets (Airtable)
├── .env.example                     # Backend secrets template
├── .streamlit/secrets.toml          # Streamlit secrets (Airtable)
├── .streamlit/secrets.toml.example  # Streamlit secrets template
├── start_all.bat                    # Windows batch launcher
├── start_all.ps1                    # PowerShell launcher
├── README.md                        # Project overview
├── docs/
│   ├── DOCUMENTATION_INDEX.md       # This file
│   ├── QUICK_REFERENCE_LOCAL_SETUP.md
│   ├── SETUP_CHECKLIST.md
│   ├── AIRTABLE_SETUP.md
│   ├── VAPI_SETUP_AND_PROMPTS.md
│   ├── VAPI_CLI_LOCAL_FORWARDING.md
│   └── END_TO_END_RUNBOOK.md
└── venv/                            # Python virtual environment
```

## 🔄 Data Flow

```
Vapi Call
    ↓
Vapi AI extracts: prospect_name, upsell_detected, email_draft, coach_score
    ↓
end-of-call-report webhook sent via Vapi CLI
    ↓
FastAPI /api/vapi/webhook receives (returns HTTP 200 immediately)
    ↓
Background task sends to Airtable API
    ↓
New row created: Call_ID, Prospect_Name, Transcript, Recording_URL, etc.
    ↓
Streamlit dashboard queries Airtable
    ↓
User sees call in table/expander with transcript, email, audio, coach score
```

## 🌐 URL Reference

| Service | URL | Purpose |
|---------|-----|---------|
| FastAPI Backend | `http://127.0.0.1:8000` | Webhook receiver & health check |
| Streamlit Dashboard | `http://localhost:8501` | Web UI for call review |
| Airtable API | `https://api.airtable.com/v0/{base_id}/{table}` | Data storage |
| Vapi CLI | Local process | Webhook forwarding (no public URL) |

## 📊 Data Schema

**Airtable Table: SalesCalls**

| Field | Type | Source | Example |
|-------|------|--------|---------|
| Call_ID | Text | `message.call.id` | `call-12345abc` |
| Prospect_Name | Text | `message.analysis.structuredData.prospect_name` | `Jordan Lee` |
| Transcript | Long Text | `message.transcript` | `(full call transcript)` |
| Recording_URL | URL | `message.recordingUrl` | `https://recordings.vapi.ai/...` |
| Upsell_Detected | Checkbox | `message.analysis.structuredData.upsell_detected` | `true` |
| Email_Draft | Long Text | `message.analysis.structuredData.email_draft` | `Hi Jordan, thanks...` |
| Coach_Score | Number | `message.analysis.structuredData.coach_score` | `8` |

## 🔐 Secrets & Credentials

All credentials are stored locally in:

- `.env` (Backend Airtable config)
- `.streamlit/secrets.toml` (Dashboard Airtable config)

**Never commit these files to version control.**

## ✅ Success Criteria

Your application is working when:

1. ✅ FastAPI backend starts without errors
2. ✅ Vapi CLI listener forwards webhooks successfully
3. ✅ Streamlit dashboard loads at `http://localhost:8501`
4. ✅ Local webhook test creates row in Airtable
5. ✅ Streamlit dashboard displays the test row
6. ✅ Real Vapi call completes and appears in dashboard within 5 seconds

## 🆘 Need Help?

1. Check [SETUP_CHECKLIST.md](SETUP_CHECKLIST.md) to validate all components
2. See [END_TO_END_RUNBOOK.md](END_TO_END_RUNBOOK.md#8-troubleshooting) for common issues
3. Review [VAPI_CLI_LOCAL_FORWARDING.md](VAPI_CLI_LOCAL_FORWARDING.md#8-vapi-cli-troubleshooting) for CLI-specific problems

---

**Last Updated:** 2026-06-26  
**Environment:** Python 3.10+, Office Network (Restricted)  
**Method:** Vapi CLI Local Forwarding (No External Tunneling)

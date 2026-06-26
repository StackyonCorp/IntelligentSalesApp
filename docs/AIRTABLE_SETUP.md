# Airtable Setup Guide

This guide configures Airtable for the FastAPI webhook and Streamlit dashboard.

## 1. Create Base and Table

1. Open Airtable and create a new base named `Intelligent Sales Assistant`.
2. Create one table named `SalesCalls`.
3. Add these exact fields and types:

- `Call_ID` (Single line text) and set as primary field
- `Prospect_Name` (Single line text)
- `Transcript` (Long text)
- `Recording_URL` (URL)
- `Upsell_Detected` (Checkbox)
- `Email_Draft` (Long text)
- `Coach_Score` (Number, integer)

## 2. Create API Token

1. Go to Airtable Account -> Developer Hub -> Personal access tokens.
2. Create a token named `intelligent-sales-token`.
3. Grant scopes:

- `data.records:read`
- `data.records:write`
- `schema.bases:read` (recommended for debugging)

4. Restrict access to your new base.
5. Copy token value (starts with `pat...`).

## 3. Get Base ID and Table Name

1. Open your base.
2. Click `Help` -> `API documentation`.
3. Copy base ID (`app...`).
4. Confirm table name exactly matches `SalesCalls`.

## 4. Configure Backend Environment

Edit `.env`:

```env
AIRTABLE_API_KEY=pat_xxxxxxxxxxxxxxxxx
AIRTABLE_BASE_ID=appxxxxxxxxxxxxxxxx
AIRTABLE_TABLE_NAME=SalesCalls
```

## 5. Configure Streamlit Secrets

Edit `.streamlit/secrets.toml`:

```toml
[connections.airtable]
type = "streamlit_airtable.AirtableConnection"
personal_access_token = "pat_xxxxxxxxxxxxxxxxx"

[airtable]
base_id = "appxxxxxxxxxxxxxxxx"
table_id = "SalesCalls"
```

## 6. Airtable API Insert Contract Used by Backend

The backend sends:

```json
{
  "fields": {
    "Call_ID": "...",
    "Prospect_Name": "...",
    "Transcript": "...",
    "Recording_URL": "...",
    "Upsell_Detected": true,
    "Email_Draft": "...",
    "Coach_Score": 8
  }
}
```

This matches Airtable REST API requirements and project SPEC.

## 7. Quick Verification in Airtable

1. After a test call finishes, refresh Airtable table.
2. Confirm one new row appears.
3. Confirm checkbox and integer fields are typed correctly.
4. Confirm `Recording_URL` is clickable.

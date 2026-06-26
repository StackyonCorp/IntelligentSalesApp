Data Model (Airtable Schema)

Call_ID (String, Primary Key)

Prospect_Name (String)

Transcript (Long Text)

Recording_URL (URL)

Upsell_Detected (Boolean)

Email_Draft (Long Text)

Coach_Score (Integer)

API Contracts

POST /api/vapi/webhook: FastAPI endpoint accepting Vapi's end-of-call-report. The endpoint must return an immediate HTTP 200 response to Vapi and process the payload asynchronously to prevent timeouts.  

POST https://api.airtable.com/v0/{BASE_ID}/{TABLE}: Airtable endpoint utilizing Authorization: Bearer $AIRTABLE_API_KEY to insert the structured payload. Rate limit bounded to 5 requests per second.  

I/O Schemas (Vapi Structured Output)

JSON
{
  "name": "SalesExtraction",
  "type": "object",
  "properties": {
    "prospect_name": {"type": "string"},
    "upsell_detected": {"type": "boolean"},
    "email_draft": {"type": "string"},
    "coach_score": {"type": "integer"}
  }
}
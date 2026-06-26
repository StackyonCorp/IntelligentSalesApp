GitHub Copilot Guardrails
Tech Stack: Stick strictly to Python 3.10+, FastAPI, httpx, pydantic, and Streamlit.

Webhooks: For any Vapi webhook endpoint, you MUST return an HTTP 200 immediately. Use asyncio.create_task() or BackgroundTasks for downstream processing to prevent Vapi timeout errors.

API Logic: When querying Airtable, always format the payload as {"fields": {...}} and authenticate using Authorization: Bearer <TOKEN>.

Data Fallbacks: When parsing the Vapi structuredData object, always use .get() methods with default fallback values (e.g., data.get("prospect_name", "Unknown")) to prevent KeyError crashes if the AI fails to extract a parameter.

No Hallucinations: Do not generate code for standard SQL databases (Postgres/MySQL) or CRMs like HubSpot. Stick strictly to Airtable REST API interactions.
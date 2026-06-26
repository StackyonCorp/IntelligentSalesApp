Use these patterns with Copilot Agent Mode:

FastAPI Generation: "Generate a FastAPI application with a single POST endpoint at /api/vapi/webhook. Create Pydantic models to parse a JSON payload containing message.type, message.recordingUrl, message.transcript, and message.analysis.structuredData. Ensure the endpoint immediately returns a 200 OK and offloads data processing to a FastAPI BackgroundTask."   

Airtable Integration: "Write an async python function using httpx to send a POST request to the Airtable API. The headers must include a Bearer token. Format the body as {'fields': {... }}. Include a try/except block to handle 429 rate limits."   

Streamlit Scaffold: "Create a Streamlit app using the st-airtable-connection module. Fetch all records from Airtable and display them. For each record, create an st.expander that shows the 'Email_Draft' column and embeds an st.audio player using the 'Recording_URL' column."
Gate 1 (Telephony): Manual outbound call can be placed via Vapi dashboard/API and audio connects.

Gate 2 (Middleware): The FastAPI console prints the end-of-call-report payload after a call finishes. Do not proceed to DB integration until Vapi successfully talks to localhost.  

Gate 3 (Database): A completed call triggers an automatic, correctly formatted new row in Airtable.

Gate 4 (UI): Streamlit launches without errors and displays the live Airtable data.
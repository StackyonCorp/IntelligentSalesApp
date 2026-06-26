Now that the project scope and specification documents are frozen, you can use GitHub Copilot (specifically Copilot Chat or Copilot Edits in VS Code) to generate the entire application rapidly.
Because GitHub Copilot relies heavily on context, the most effective strategy is to open your REQUIREMENTS.md and SPEC.md files in VS Code so they are active in your editor, and then feed Copilot the following sequential prompts. Do not ask it to build the whole app at once; build it phase-by-phase.
Here is the step-by-step process and the exact prompt sequences to use.
Step 1: Environment and Dependencies
First, set up your local environment. Open your VS Code terminal and run:
Bash
mkdir sales-tech-assistant
cd sales-tech-assistant
python -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate
pip install fastapi uvicorn pydantic httpx streamlit st-airtable-connection python-dotenv
Step 2: Generating the FastAPI Webhook (main.py)
You need a webhook to catch the data when a call finishes. Vapi sends an end-of-call-report payload that contains the call metadata, transcript, recordingUrl, and the AI-extracted structuredData.
Paste this prompt into Copilot:
"@workspace Create a new file named main.py. Write a FastAPI application with a single POST endpoint at /api/vapi/webhook. Create Pydantic models to accept a JSON payload where message.type equals 'end-of-call-report'. The payload will contain message.call.id, message.transcript, message.recordingUrl, and message.analysis.structuredData. The endpoint must immediately return an HTTP 200 OK JSON response to prevent timeout errors and offload the actual data processing to a FastAPI BackgroundTask. For the structured data parsing, strictly use dictionary .get() methods with default fallback values to prevent KeyError exceptions."
Step 3: Generating the Airtable Integration
Next, the BackgroundTask needs to push the extracted data to Airtable via their REST API. The API strictly requires a Bearer token and the payload body wrapped in a {"fields": {...}} object.
Paste this prompt into Copilot:
"@workspace In main.py, create an asynchronous function named sync_to_airtable that takes the parsed webhook data as an argument. Use the httpx library to send an HTTP POST request to https://api.airtable.com/v0/{base_id}/{table_name}. Load the base ID, table name, and AIRTABLE_API_KEY from environment variables using python-dotenv. Ensure the request headers include Authorization: Bearer <token> and Content-Type: application/json. Map the extracted Vapi variables to standard Airtable CRM columns (Unique_Call_ID, Prospect_Identity, Raw_Transcript, Call_Recording_Audio, Upsell_Opportunity, Generated_Follow_Up, Agent_Coach_Score). Wrap the request in a try/except block to handle potential network errors."
Step 4: Generating the Streamlit Dashboard (dashboard.py)
Finally, you need the frontend visualization. Streamlit has a dedicated connection library called st-airtable-connection that makes pulling data from Airtable incredibly simple.
Paste this prompt into Copilot:
"@workspace Create a new file named dashboard.py. Write a Streamlit application that uses the st-airtable-connection library to fetch all records from our Airtable base. Display high-level metrics at the top using st.metric (e.g., Total Calls, Total Upsells). Below that, render the Airtable data into an interactive st.dataframe. Next, iterate over the rows using a for loop, and create an st.expander for each call record. Inside the expander, display the 'Raw_Transcript' and 'Generated_Follow_Up' text, and embed a playable media widget using st.audio mapped to the 'Call_Recording_Audio' URL column."
Step 5: Connecting and Testing the Pipeline
Once Copilot generates the code, you can run the pipeline locally:
Configure Secrets: Create a .env file for the FastAPI backend and a .streamlit/secrets.toml file for the frontend to hold your Airtable API keys and Base IDs.
Start the Backend: Run uvicorn main:app --port 8000 in your terminal.
Expose to the Internet: Open a new terminal and use ngrok to expose your local server: ngrok http 8000. Copy the public HTTPS URL it generates. Alternatively, you can use the Vapi CLI command vapi listen --forward-to localhost:8000/api/vapi/webhook to route events directly to your local machine.
Configure Vapi: Paste your ngrok URL (or ensure your CLI is listening) into the "Server URL" settings of your Vapi Assistant dashboard so it knows where to send the end-of-call-report webhook.
Start the Dashboard: Open a third terminal and run streamlit run dashboard.py.
By feeding Copilot these constrained, phase-specific prompts, it will generate production-ready integration code without hallucinating incorrect API structures.


Problem Statement
Sales representatives lose hours daily to manual data entry, call logging, and drafting follow-up emails, reducing their active selling time. This project solves that by deploying an AI voice assistant that conducts the call, extracts critical CRM data automatically, spots upsell opportunities, and drafts follow-up emails instantly.

In-Scope Features

Outbound Call Execution: Initiate outbound calls to real phone numbers using Vapi.

Structured Data Extraction: Utilize an AI JSON schema to extract CRM details, buying signals, and coaching feedback from the call transcript.

Automated Webhook Processing: A FastAPI backend that intercepts the end-of-call-report payload and processes the recording, transcript, and data.  

Airtable Database Sync: Automatic insertion of extracted data into an Airtable base via REST API.  

Streamlit Dashboard: A visual interface to aggregate call logs, play call recordings, and display AI-generated insights.  

Out-of-Scope Features

Complex CRM Integration (Salesforce/HubSpot): Prohibitive for a 2-week timeline; requires complex OAuth and data mapping.

Automated Email Sending: Too risky for an MVP; drafts will be saved for a "human-in-the-loop" review.

Inbound Call Routing: Scope is limited strictly to outbound demonstration flows.

Assumptions

Environment: Python 3.10+, utilizing ngrok for local webhook testing.  

Data: Test calls will be conducted with mock prospects (peers) to generate transcripts.

Integration: Vapi handles all LLM, TTS, and STT heavy lifting.  

LLM: The system will use GPT-4o or Claude 3.5 Sonnet for structured extraction.  

Success Criteria

The system successfully executes end-to-end outbound test calls to a human tester.

100% of completed calls accurately pass data through the FastAPI webhook and generate a new row in Airtable.  

The Streamlit dashboard successfully renders the Airtable data, including a playable audio artifact via the recordingUrl.  

2-Week Capacity Reality Check
This scope is highly achievable within 14 days because it relies on microservices and avoids heavy frontend frameworks or monolithic CRMs. By leveraging Vapi's native Structured Outputs, we bypass writing complex Natural Language Processing (NLP) scripts. Using Streamlit and Airtable allows a full UI/DB deployment in hours instead of days.
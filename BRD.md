Business Requirements Document (BRD)

Executive Summary: The "Intelligent Sales Rep" Assistant is an AI-powered voice telephony system designed to boost sales representative productivity. It automates administrative tasks such as CRM data entry and follow-up email drafting, allowing human representatives to focus on complex negotiations.

Business Objectives:

Eliminate manual CRM data entry for sales interactions.

Reduce time spent drafting personalized follow-up communications.

Identify upselling and cross-selling opportunities accurately.

Establish an objective, 100% call-auditing process for continuous sales coaching.

Target Audience: Sales Representatives (end-users of the dashboard) and Sales Managers (end-users of the coaching metrics).

Functional Requirements:

Telephony Engine: The system must be capable of initiating outbound phone calls to real phone numbers.

Transcription & Recording: The system must generate a full text transcript and a playable audio recording of every interaction.

Structured Data Extraction: The system must utilize strict JSON schema definitions to deterministically extract specific data points (demographics, buying signals, email drafts, coaching scores) rather than relying on parsing free-form summary transcripts.  

Automated Data Sync: The system must automatically capture the end-of-call-report payload upon call completion, which includes the call metadata, transcript, recording URL, and the extracted JSON data.  

Database Storage: Extracted data must be synchronized to a low-code, accessible relational database platform.  

User Interface: A central dashboard must visualize the aggregated call logs, generated emails, and actionable insights.

Minimum Viable Product (MVP)

To guarantee delivery within the two-week capstone timeframe, the MVP avoids complex enterprise platforms (like Salesforce or HubSpot) and relies on an agile, code-first microservices stack generated with the assistance of GitHub Copilot.

Tech Stack:

Voice AI & Orchestration: Vapi

Middleware: Python FastAPI

Database/CRM: Airtable

Frontend Dashboard: Streamlit

MVP Scope of Delivery:

Vapi Assistant Setup: A Vapi assistant configured with a specific system prompt acting as a sales agent. It will be configured with a "Structured Output" JSON schema instructing the AI to extract four specific items during the call: CRM data (Name/Company), an Upsell Boolean (True/False), a drafted follow-up email string, and a coaching score integer.  

FastAPI Webhook Handler: A single Python endpoint (running locally and exposed via a tunneling service) that acts as the bridge. It will exclusively listen for Vapi's end-of-call-report webhook.  

Airtable Logging: Once the FastAPI server receives the webhook, it will parse the extracted JSON data, the raw transcript, and the recordingUrl. The script will then execute a standard REST API POST request to push this data into a single, pre-configured Airtable Base.  

Interactive Streamlit Dashboard: A basic Python Streamlit application that connects to the Airtable base. It will display a simple table of all completed calls. When a user clicks on a specific call row, it will expand to show the playable audio recording, the text transcript, the generated follow-up email, and the coaching feedback.
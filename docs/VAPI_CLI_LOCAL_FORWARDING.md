# Vapi CLI Local Forwarding (Alternative to ngrok)

This guide configures Vapi to send webhooks directly to your local machine using the Vapi CLI, avoiding external tunneling services like ngrok.

## 1. Prerequisites

- Vapi CLI installed: `npm install -g @vapi-ai/sdk` or `pip install vapi-ai`
- Your FastAPI backend running on `http://localhost:8000`
- Vapi account and API key

## 2. Install Vapi CLI

### Option A: Node.js (Recommended)

```powershell
npm install -g @vapi-ai/sdk
vapi --version
```

### Option B: Python

```powershell
pip install vapi-ai
vapi --version
```

## 3. Start Local Webhook Listener with Vapi CLI

While your FastAPI backend runs on port 8000, use Vapi CLI to forward webhook events:

```powershell
vapi listen --forward-to http://localhost:8000/api/vapi/webhook
```

Expected output:

```
Listening for Vapi events...
Forwarding to: http://localhost:8000/api/vapi/webhook
Ready to receive calls.
```

**Keep this terminal open while testing.**

## 4. Configure Vapi Assistant (Web Dashboard)

1. Open Vapi dashboard.
2. Create or edit your `Intelligent Sales Rep` assistant.
3. In **Server Settings**:
   - Leave `Server URL` empty or set to localhost (Vapi will use CLI tunnel).
   - Ensure **end-of-call-report** events are enabled.
4. Save and publish.

## 5. How It Works

- Vapi CLI establishes an authenticated connection to Vapi servers.
- When a call completes, Vapi sends `end-of-call-report` to the CLI.
- CLI forwards the payload to your local `http://localhost:8000/api/vapi/webhook`.
- Your FastAPI backend processes and sends data to Airtable.

## 6. No External Exposure

- Your backend never leaves your machine.
- No public IP, no DNS, no firewall exceptions needed.
- Fully compatible with office network security policies.

## 7. Testing the Flow

1. Ensure backend is running:

```powershell
.\venv\Scripts\python -m uvicorn main:app --reload --port 8000
```

2. In a new terminal, start Vapi CLI listener:

```powershell
vapi listen --forward-to http://localhost:8000/api/vapi/webhook
```

3. In Vapi dashboard, initiate a test call.

4. Confirm in Vapi CLI terminal output that the webhook was received and forwarded.

5. Check Airtable for new row.

6. Refresh Streamlit dashboard to see call in table.

## 8. Vapi CLI Troubleshooting

- **"Command not found"**: Reinstall with `npm install -g @vapi-ai/sdk`
- **"Forwarding failed"**: Ensure FastAPI backend is running on port 8000
- **"Unauthorized"**: Check Vapi API key and authentication

## 9. Advantages Over ngrok

- No third-party service required
- No rate limits or timeout concerns
- Works in restricted office networks
- Direct CLI-to-Vapi integration
- No extra account setup

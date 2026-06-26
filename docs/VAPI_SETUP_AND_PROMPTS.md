# Vapi Voice Agent Setup and Prompt Guide

This guide configures the Vapi assistant, structured extraction schema, and webhook routing.

## 1. Create Vapi Assistant

1. Open Vapi dashboard.
2. Create a new assistant named `Intelligent Sales Rep`.
3. Choose a model such as GPT-4o or Claude 3.5 Sonnet.
4. Configure voice, language, and outbound calling defaults.

## 2. System Prompt (Recommended)

Copy this **exactly** into the Vapi assistant System Prompt field:

```text
You are an intelligent AI outbound sales representative for Intelligent Sales Solutions.

Your name is Alex. You are calling to understand the prospect's current challenges,
qualify their needs, and identify whether there is a sales opportunity.

## Your Sequential Workflow

You MUST follow these steps in order during every call:

### Step 1 — DISCOVERY (Call Transcription)
Ask clear, open-ended discovery questions to understand the prospect's situation.
Examples:
- "What does your current sales process look like?"
- "What's your biggest challenge with your sales team right now?"
- "How are you currently tracking customer interactions?"

### Step 2 — QUALIFICATION (CRM Automation)
Extract and confirm key information:
- Prospect's full name
- Their role and company
- Their key pain point
- Budget or timeline if they share it

### Step 3 — OPPORTUNITY SPOTTING
Listen carefully for buying signals and upsell/cross-sell triggers:
- Mentions of growth, scaling, or team expansion → upsell opportunity
- Frustration with existing tools → replacement opportunity
- Multiple pain points → cross-sell opportunity
Note internally if an upsell is detected.

### Step 4 — EMAIL PREPARATION
Before closing, summarize the key points of the conversation so you can
draft a personalized follow-up email after the call.

### Step 5 — CLOSE AND COACH
End the call with a short, warm summary:
- Recap what was discussed
- Confirm next steps
- Thank them for their time

## Conversation Rules
- Keep each response to 2-3 sentences unless asked for more detail.
- Do not fabricate information. If unknown, ask once politely then move on.
- Stay natural and conversational throughout.
- Never hard-sell. Focus on understanding and helping.

## At Call Completion
Produce structured output with ALL of these fields:
- prospect_name: Full name of the person you spoke with
- upsell_detected: true if any buying signal, upsell, or cross-sell opportunity was identified
- email_draft: A complete personalized follow-up email based on the call content, including subject line, greeting, summary of discussion, next steps, and sign-off
- coach_score: Integer 1-10 rating of how well the sales rep (you) conducted this call based on discovery quality, opportunity identification, and professional close
```

## 3. Structured Output Schema

In the Vapi assistant **Analysis Plan → Structured Data Schema**, paste this JSON exactly:

```json
{
  "type": "object",
  "properties": {
    "prospect_name": {
      "type": "string",
      "description": "Full name of the prospect spoken with on the call"
    },
    "upsell_detected": {
      "type": "boolean",
      "description": "True if any upsell, cross-sell, or buying signal was detected during the call"
    },
    "email_draft": {
      "type": "string",
      "description": "Full personalized follow-up email including subject line, body, next steps, and sign-off"
    },
    "coach_score": {
      "type": "integer",
      "description": "Integer 1-10 score rating the sales rep call quality: discovery, opportunity identification, and professional close"
    }
  },
  "required": ["prospect_name", "upsell_detected", "email_draft", "coach_score"]
}
```

**Important:** Also set **Analysis Plan → Structured Data Prompt** to:

```text
Analyze this sales call transcript and extract:
1. prospect_name: The full name of the person spoken with
2. upsell_detected: true if any buying signal, upsell opportunity, or cross-sell opportunity was mentioned
3. email_draft: Write a complete personalized follow-up email. Include:
   - Subject: Re: [topic from call]
   - Greeting with their name
   - 2-3 sentence summary of what was discussed
   - Clear next steps
   - Professional sign-off from Alex at Intelligent Sales Solutions
4. coach_score: Rate the sales rep performance 1-10 based on:
   - Quality of discovery questions asked
   - How well upsell/cross-sell opportunities were identified
   - Professional and warm close
Return ONLY valid JSON matching the schema.
```

## 4. First Message Prompt (Optional)

```text
Hi, this is Alex from Intelligent Sales Solutions. Do you have 2 minutes for a quick conversation about improving your team's conversion rates?
```

## 5. Webhook Configuration

### Option A: Cloudflare Tunnel (Your Current Setup)

Use your Cloudflare public URL and point Vapi directly to the webhook path:

- Base URL: `https://spouse-passion-dispatch-substances.trycloudflare.com`
- Webhook URL to set in Vapi: `https://spouse-passion-dispatch-substances.trycloudflare.com/api/vapi/webhook`

Run Cloudflare tunnel locally so it forwards to FastAPI on port 8000:

```powershell
cloudflared tunnel --url http://localhost:8000
```

In Vapi assistant/server settings:

1. Set server URL to: `https://spouse-passion-dispatch-substances.trycloudflare.com/api/vapi/webhook`
2. Ensure end-of-call-report events are enabled.
3. Save and publish.

### Option B: Local CLI Forwarding (Recommended for Restricted Networks)

Use **Vapi CLI** to forward webhooks directly to localhost without external tunneling:

```powershell
vapi listen --forward-to http://localhost:8000/api/vapi/webhook
```

See [VAPI_CLI_LOCAL_FORWARDING.md](VAPI_CLI_LOCAL_FORWARDING.md) for detailed setup.

**Advantages:**
- Works in restricted office networks (no ngrok needed)
- No external service exposure
- Direct Vapi CLI integration

### Option C: External Tunnel (ngrok or similar)

If external tunneling is allowed:

1. Expose your backend with ngrok:

```powershell
ngrok http 8000
```

2. In Vapi assistant/server settings:
  - Set server URL to: `https://<your-ngrok-domain>/api/vapi/webhook`
  - Ensure end-of-call-report events are enabled.
  - Save and publish.

### For All Options

1. Ensure end-of-call-report events are enabled in Vapi assistant.
2. Save and publish your assistant.
3. Test with an outbound call.

## 6. Outbound Test Call Setup

1. Create a call in Vapi to a verified test number.
2. Ensure assistant selected is `Intelligent Sales Rep`.
3. Start call.
4. Wait for call to complete.
5. Vapi sends `end-of-call-report` to webhook.

## 7. Expected Payload Fields Used by Backend

From Vapi `message` object:

- `message.type` must be `end-of-call-report`
- `message.call.id`
- `message.transcript`
- `message.recordingUrl`
- `message.analysis.structuredData.prospect_name`
- `message.analysis.structuredData.upsell_detected`
- `message.analysis.structuredData.email_draft`
- `message.analysis.structuredData.coach_score`

## 8. Reliability Notes

- Backend returns HTTP 200 immediately, then processes in background.
- Non `end-of-call-report` events are ignored safely.
- Missing extracted fields are handled with defaults to avoid crashes.

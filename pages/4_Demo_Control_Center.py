import json

import streamlit as st

from sales_dashboard.common import (
    get_default_vapi_api_key,
    init_page,
    load_filtered_calls,
    render_role_hint,
    send_test_call_event,
    trigger_vapi_outbound_call,
    trigger_vapi_raw_payload,
)


init_page(
    page_title="Demo Control Center",
    caption="End-to-end showcase controls: webhook simulation plus real Vapi outbound call trigger.",
)

calls_df, role = load_filtered_calls()
render_role_hint(role)

if not calls_df.empty:
    st.metric("Current Calls In Dashboard", int(len(calls_df)))

st.subheader("System Architecture — Sequential Pipeline")
st.caption("Every Vapi call flows through these 5 stages automatically.")

pipeline_cols = st.columns(5)
stages = [
    ("📞", "Step 1", "Call\nTranscription", "Real-time audio → text transcription"),
    ("🗂️", "Step 2", "CRM\nAutomation", "Extracts fields → Airtable sync"),
    ("💰", "Step 3", "Opportunity\nSpotting", "AI detects upsell/cross-sell signals"),
    ("✉️", "Step 4", "Email\nGeneration", "Personalized follow-up email drafted"),
    ("🏆", "Step 5", "Sales\nCoach", "Rep performance scored 1–10 with feedback"),
]
for col, (icon, label, title, desc) in zip(pipeline_cols, stages):
    with col:
        st.markdown(
            f"""
            <div style="text-align:center; border:1px solid #444; border-radius:10px; padding:12px 6px;">
                <div style="font-size:2rem;">{icon}</div>
                <div style="font-size:0.7rem; color:#888;">{label}</div>
                <div style="font-weight:700; font-size:0.85rem;">{title}</div>
                <div style="font-size:0.72rem; color:#aaa; margin-top:4px;">{desc}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
st.markdown(
    "<p style='text-align:center;color:#666;margin-top:8px;'>"
    "Vapi Call &nbsp;→&nbsp; FastAPI Webhook &nbsp;→&nbsp; Airtable CRM &nbsp;→&nbsp; Streamlit Dashboard"
    "</p>",
    unsafe_allow_html=True,
)
st.divider()

st.subheader("Demo Checklist")
st.markdown(
    "1. Keep backend running on http://127.0.0.1:8000  \n"
    "2. Keep Streamlit running on http://localhost:8501  \n"
    "3. Use Cloudflare webhook URL in Vapi: https://spouse-passion-dispatch-substances.trycloudflare.com/api/vapi/webhook  \n"
    "4. Trigger test webhook from this page or a real outbound call via Vapi API"
)

st.divider()

st.subheader("A) Webhook Simulation (Fast Validation)")
default_webhook = "https://spouse-passion-dispatch-substances.trycloudflare.com/api/vapi/webhook"
webhook_url = st.text_input("Webhook URL", value=default_webhook)

with st.form("demo_webhook_form"):
    prospect_name = st.text_input("Prospect name", value="Demo Prospect")
    transcript = st.text_area(
        "Call transcript",
        value="Prospect asked for enterprise pricing and timeline. Interested in annual contract.",
        height=130,
    )
    upsell = st.checkbox("Upsell detected", value=True)
    coach_score = st.slider("Coach score", min_value=0, max_value=10, value=8)
    submit_webhook = st.form_submit_button("Send Demo Webhook Event")

if submit_webhook:
    ok, message = send_test_call_event(
        webhook_url=webhook_url,
        prospect_name=prospect_name,
        transcript=transcript,
        upsell=upsell,
        coach_score=coach_score,
    )
    if ok:
        st.success(message)
        st.cache_data.clear()
        st.rerun()
    else:
        st.error(message)

st.divider()

st.subheader("B) Real Vapi Outbound Call Trigger")
st.caption("This sends a call request to Vapi API so you can demo a real phone call flow.")

with st.form("vapi_outbound_call_form"):
    vapi_api_key = st.text_input("Vapi API Key", value=get_default_vapi_api_key(), type="password")
    assistant_id = st.text_input("Vapi Assistant ID", value="")
    customer_number = st.text_input("Customer Phone Number (E.164)", value="+1")
    phone_number_id = st.text_input("Vapi Phone Number ID (optional)", value="")
    metadata_text = st.text_area(
        "Metadata JSON (optional)",
        value='{"demo":"sales-tech-showcase","source":"streamlit-demo"}',
        height=90,
    )
    submit_vapi_call = st.form_submit_button("Trigger Real Outbound Call")

if submit_vapi_call:
    metadata: dict = {}
    if metadata_text.strip():
        try:
            metadata = json.loads(metadata_text)
        except json.JSONDecodeError as exc:
            st.error(f"Invalid metadata JSON: {exc}")
            metadata = {}

    if not vapi_api_key.strip() or not assistant_id.strip() or not customer_number.strip():
        st.error("Vapi API key, assistant id, and customer number are required.")
    else:
        ok, message = trigger_vapi_outbound_call(
            api_key=vapi_api_key.strip(),
            assistant_id=assistant_id.strip(),
            customer_number=customer_number.strip(),
            phone_number_id=phone_number_id.strip(),
            metadata=metadata,
        )
        if ok:
            st.success(message)
        else:
            st.error(message)

st.subheader("C) Advanced Vapi Raw Payload")
default_raw_payload = json.dumps(
    {
        "assistantId": "your-assistant-id",
        "customer": {"number": "+15555550123"},
        "phoneNumberId": "optional-phone-number-id",
        "metadata": {"demo": "raw-payload"},
    },
    indent=2,
)

raw_payload = st.text_area("Raw JSON payload for POST https://api.vapi.ai/call", value=default_raw_payload, height=220)
advanced_vapi_key = st.text_input("Vapi API Key (Advanced)", value=get_default_vapi_api_key(), type="password")
if st.button("Send Raw Vapi Payload", width="stretch"):
    if not advanced_vapi_key.strip():
        st.error("Vapi API key required for raw payload call.")
    else:
        ok, message = trigger_vapi_raw_payload(advanced_vapi_key.strip(), raw_payload)
        if ok:
            st.success(message)
        else:
            st.error(message)

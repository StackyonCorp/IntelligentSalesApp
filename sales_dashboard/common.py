import json
import os
import uuid
from typing import Any

import httpx
import pandas as pd
import streamlit as st
from streamlit_airtable import AirtableConnection
from streamlit_autorefresh import st_autorefresh  # type: ignore[reportMissingImports]


def init_page(page_title: str, caption: str) -> None:
    st.set_page_config(page_title=page_title, layout="wide", initial_sidebar_state="expanded")
    st.title("Intelligent Sales Rep Assistant")
    st.caption(caption)


def render_page_links() -> None:
    st.sidebar.markdown("### Navigation")
    st.sidebar.page_link("dashboard.py", label="Executive Overview")
    st.sidebar.page_link("pages/1_Contacts_360.py", label="Contacts 360")
    st.sidebar.page_link("pages/2_Deals_Board.py", label="Deals Board")
    st.sidebar.page_link("pages/3_Call_Intelligence.py", label="Call Intelligence")
    st.sidebar.page_link("pages/4_Demo_Control_Center.py", label="Demo Control Center")
    st.sidebar.divider()


def to_bool(value: object) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value != 0
    if isinstance(value, str):
        return value.strip().lower() in {"true", "yes", "1", "y"}
    return False


def to_int(value: object, default: int = 0) -> int:
    try:
        if value in (None, ""):
            return default
        return int(value)
    except (TypeError, ValueError):
        return default


def compute_call_stage(row: pd.Series) -> str:
    has_transcript = bool(str(row.get("Transcript", "")).strip())
    has_crm = bool(str(row.get("Call_ID", "")).strip()) and bool(str(row.get("Prospect_Name", "")).strip())
    has_opportunity = to_bool(row.get("Upsell_Detected", False))
    has_email = bool(str(row.get("Email_Draft", "")).strip())
    has_coaching = to_int(row.get("Coach_Score", 0), 0) > 0

    if has_coaching:
        return "Coaching Complete"
    if has_email:
        return "Email Drafted"
    if has_opportunity:
        return "Opportunity Flagged"
    if has_crm:
        return "CRM Updated"
    if has_transcript:
        return "Transcribed"
    return "Received"


@st.cache_data(ttl=10)
def load_records(base_id: str, table_id: str) -> pd.DataFrame:
    conn = st.connection("airtable", type=AirtableConnection)
    data = conn.query(base_id=base_id, table_id=table_id, ttl=10)
    if data is None:
        return pd.DataFrame()
    if not isinstance(data, pd.DataFrame):
        data = pd.DataFrame(data)
    return data.copy()


def normalize_calls(df: pd.DataFrame) -> pd.DataFrame:
    required_columns = [
        "Call_ID",
        "Prospect_Name",
        "Transcript",
        "Recording_URL",
        "Upsell_Detected",
        "Email_Draft",
        "Coach_Score",
    ]
    for col in required_columns:
        if col not in df.columns:
            df[col] = ""

    df["Call_ID"] = df["Call_ID"].fillna("").astype(str)
    df["Prospect_Name"] = df["Prospect_Name"].fillna("Unknown").astype(str)
    df["Transcript"] = df["Transcript"].fillna("").astype(str)
    df["Recording_URL"] = df["Recording_URL"].fillna("").astype(str)
    df["Email_Draft"] = df["Email_Draft"].fillna("").astype(str)
    df["Upsell_Detected"] = df["Upsell_Detected"].apply(to_bool)
    df["Coach_Score"] = df["Coach_Score"].apply(lambda x: to_int(x, 0))
    df["Pipeline_Stage"] = df.apply(compute_call_stage, axis=1)
    return df


def build_contacts_360(df: pd.DataFrame) -> pd.DataFrame:
    contacts = (
        df.sort_values(by=["Prospect_Name", "Coach_Score"], ascending=[True, False])
        .groupby("Prospect_Name", as_index=False)
        .agg(
            Calls=("Call_ID", "count"),
            Upsells=("Upsell_Detected", "sum"),
            Avg_Coach_Score=("Coach_Score", "mean"),
            Best_Coach_Score=("Coach_Score", "max"),
            Latest_Transcript=("Transcript", "last"),
            Latest_Email_Draft=("Email_Draft", "last"),
            Latest_Recording_URL=("Recording_URL", "last"),
            Last_Call_ID=("Call_ID", "last"),
        )
    )
    contacts["Avg_Coach_Score"] = contacts["Avg_Coach_Score"].round(1)
    contacts["Priority"] = contacts.apply(
        lambda r: "High" if r["Upsells"] > 0 else ("Medium" if r["Avg_Coach_Score"] >= 6 else "Low"),
        axis=1,
    )
    return contacts.sort_values(
        by=["Priority", "Upsells", "Calls", "Avg_Coach_Score"],
        ascending=[True, False, False, False],
    )


def build_deals_board(df: pd.DataFrame) -> pd.DataFrame:
    deals = (
        df.groupby("Prospect_Name", as_index=False)
        .agg(
            Calls=("Call_ID", "count"),
            Upsell_Flagged=("Upsell_Detected", "max"),
            Avg_Coach_Score=("Coach_Score", "mean"),
            Last_Call_ID=("Call_ID", "last"),
            Last_Email_Draft=("Email_Draft", "last"),
        )
        .rename(columns={"Prospect_Name": "Deal"})
    )
    deals["Avg_Coach_Score"] = deals["Avg_Coach_Score"].fillna(0).round(1)

    def classify_stage(row: pd.Series) -> str:
        if row["Upsell_Flagged"] and row["Avg_Coach_Score"] >= 8:
            return "Closed Won"
        if row["Upsell_Flagged"]:
            return "Proposal"
        if row["Calls"] >= 2:
            return "Qualified"
        return "Discovery"

    deals["Stage"] = deals.apply(classify_stage, axis=1)
    return deals


def apply_filters(df: pd.DataFrame, search_term: str, only_upsells: bool, min_coach: int) -> pd.DataFrame:
    out = df.copy()
    if search_term:
        out = out[out["Prospect_Name"].str.lower().str.contains(search_term, na=False)]
    if only_upsells:
        out = out[out["Upsell_Detected"]]
    if min_coach > 0:
        out = out[out["Coach_Score"] >= min_coach]
    return out


def ensure_filters() -> tuple[str, bool, int, str, bool]:
    with st.sidebar:
        render_page_links()
        st.header("Global Controls")
        role = st.radio("Role View", ["Sales Rep", "Sales Manager"], index=0)
        auto_refresh = st.toggle("Auto refresh every 15s", value=True)
        if st.button("Manual Refresh", width="stretch"):
            st.cache_data.clear()
            st.rerun()

        st.divider()
        search_term = st.text_input("Filter by prospect", value="").strip().lower()
        only_upsells = st.checkbox("Show only upsell opportunities", value=False)
        min_coach = st.slider("Minimum coach score", min_value=0, max_value=10, value=0)

    if auto_refresh:
        st_autorefresh(interval=15000, key="calls_autorefresh")

    return search_term, only_upsells, min_coach, role, auto_refresh


def load_filtered_calls() -> tuple[pd.DataFrame, str]:
    base_id = st.secrets.get("airtable", {}).get("base_id", "")
    table_id = st.secrets.get("airtable", {}).get("table_id", "")
    if not base_id or not table_id:
        st.error("Missing Airtable secrets. Add [airtable].base_id and [airtable].table_id in .streamlit/secrets.toml")
        st.stop()

    search_term, only_upsells, min_coach, role, _ = ensure_filters()

    raw_df = load_records(base_id=base_id, table_id=table_id)
    if raw_df.empty:
        return pd.DataFrame(columns=["Call_ID", "Prospect_Name", "Transcript", "Recording_URL", "Upsell_Detected", "Email_Draft", "Coach_Score", "Pipeline_Stage"]), role

    calls_df = normalize_calls(raw_df)
    return apply_filters(calls_df, search_term, only_upsells, min_coach), role


def render_role_hint(role: str) -> None:
    if role == "Sales Manager":
        st.info("Manager view enabled: team-level metrics, pipeline health, and portfolio oversight.")
    else:
        st.info("Sales Rep view enabled: call-level actions, follow-ups, and coaching improvements.")


def send_test_call_event(webhook_url: str, prospect_name: str, transcript: str, upsell: bool, coach_score: int) -> tuple[bool, str]:
    payload = {
        "message": {
            "type": "end-of-call-report",
            "call": {"id": f"ui-test-{uuid.uuid4().hex[:8]}"},
            "transcript": transcript,
            "recordingUrl": "",
            "analysis": {
                "structuredData": {
                    "prospect_name": prospect_name,
                    "upsell_detected": upsell,
                    "email_draft": f"Hi {prospect_name}, thank you for your time today. Here is a quick follow-up.",
                    "coach_score": coach_score,
                }
            },
        }
    }
    try:
        response = httpx.post(webhook_url, json=payload, timeout=20.0)
        response.raise_for_status()
        return True, "Test call submitted successfully. Dashboard refreshing..."
    except Exception as exc:
        return False, f"Failed to send test event: {exc}"


def trigger_vapi_outbound_call(
    api_key: str,
    assistant_id: str,
    customer_number: str,
    phone_number_id: str,
    metadata: dict[str, Any] | None = None,
) -> tuple[bool, str]:
    payload: dict[str, Any] = {
        "assistantId": assistant_id,
        "customer": {"number": customer_number},
    }
    if phone_number_id.strip():
        payload["phoneNumberId"] = phone_number_id.strip()
    if metadata:
        payload["metadata"] = metadata

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    try:
        response = httpx.post("https://api.vapi.ai/call", headers=headers, json=payload, timeout=25.0)
        response.raise_for_status()
        body = response.json()
        call_id = body.get("id", "unknown")
        return True, f"Outbound call triggered successfully. Vapi call id: {call_id}"
    except httpx.HTTPStatusError as exc:
        return False, f"Vapi API error {exc.response.status_code}: {exc.response.text}"
    except Exception as exc:
        return False, f"Failed to trigger Vapi outbound call: {exc}"


def trigger_vapi_raw_payload(api_key: str, raw_payload: str) -> tuple[bool, str]:
    try:
        payload = json.loads(raw_payload)
    except json.JSONDecodeError as exc:
        return False, f"Invalid JSON payload: {exc}"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    try:
        response = httpx.post("https://api.vapi.ai/call", headers=headers, json=payload, timeout=25.0)
        response.raise_for_status()
        body = response.json()
        return True, f"Raw payload sent. Vapi call id: {body.get('id', 'unknown')}"
    except httpx.HTTPStatusError as exc:
        return False, f"Vapi API error {exc.response.status_code}: {exc.response.text}"
    except Exception as exc:
        return False, f"Failed to submit raw payload: {exc}"


def get_default_vapi_api_key() -> str:
    return os.getenv("VAPI_API_KEY", "")

import streamlit as st

from sales_dashboard.common import init_page, load_filtered_calls, render_role_hint


init_page(
    page_title="Call Intelligence",
    caption="Sequential pipeline: Transcription → CRM Automation → Opportunity Spotting → Email Generation → Sales Coach",
)

calls_df, role = load_filtered_calls()
render_role_hint(role)

if calls_df.empty:
    st.warning("No call records available yet. Trigger a call from Demo Control Center.")
    st.stop()


def _stage_badge(check: bool) -> str:
    return "\u2705" if check else "\u23f3"


def render_pipeline_steps(row: "pd.Series") -> None:  # type: ignore[name-defined]
    transcript = str(row.get("Transcript", "")).strip()
    prospect = str(row.get("Prospect_Name", "")).strip()
    upsell = bool(row.get("Upsell_Detected", False))
    email = str(row.get("Email_Draft", "")).strip()
    coach_score = int(row.get("Coach_Score", 0))
    recording_url = str(row.get("Recording_URL", "")).strip()

    # ── Step 1: Call Transcription ───────────────────────────────────
    with st.container(border=True):
        st.markdown(f"### {_stage_badge(bool(transcript))} Step 1 — Call Transcription")
        st.caption("Real-time transcription of the sales call audio.")
        if transcript:
            st.write(transcript)
            if recording_url:
                st.audio(recording_url)
        else:
            st.info("Transcript not yet available for this call.")

    # ── Step 2: CRM Automation ───────────────────────────────────────
    crm_ready = bool(prospect)
    with st.container(border=True):
        st.markdown(f"### {_stage_badge(crm_ready)} Step 2 — CRM Automation")
        st.caption("Key information extracted from transcript and logged to CRM (Airtable).")
        if crm_ready:
            col1, col2, col3 = st.columns(3)
            col1.metric("Prospect Name", prospect)
            col2.metric("Call ID", str(row.get("Call_ID", "")))
            col3.metric("Pipeline Stage", str(row.get("Pipeline_Stage", "")))
        else:
            st.info("CRM fields not yet populated.")

    # ── Step 3: Opportunity Spotting ─────────────────────────────────
    with st.container(border=True):
        st.markdown(f"### {_stage_badge(True)} Step 3 — Opportunity Spotting")
        st.caption("AI analysis of buying signals and upsell or cross-sell opportunities.")
        if upsell:
            st.success("\U0001f4b0 **Upsell / Cross-sell Opportunity Detected** — Follow up with a targeted offer.")
        else:
            st.info("No upsell opportunity flagged on this call.")

    # ── Step 4: Email Generation ─────────────────────────────────────
    with st.container(border=True):
        st.markdown(f"### {_stage_badge(bool(email))} Step 4 — Email Generation")
        st.caption("Personalized follow-up email drafted automatically from call content.")
        if email:
            st.text_area(
                "Generated Email Draft",
                value=email,
                height=220,
                key=f"email_{row.get('Call_ID', '')}",
                disabled=True,
            )
        else:
            st.info("Email draft not yet generated for this call.")

    # ── Step 5: Sales Coach ──────────────────────────────────────────
    with st.container(border=True):
        st.markdown(f"### {_stage_badge(coach_score > 0)} Step 5 — Sales Coach Feedback")
        st.caption("AI scoring and feedback on rep performance across discovery, opportunity identification, and close.")
        if coach_score > 0:
            bar_cols = st.columns([2, 3])
            with bar_cols[0]:
                st.metric("Coach Score", f"{coach_score} / 10")
            with bar_cols[1]:
                if coach_score >= 8:
                    st.success(f"\U0001f3c6 Strong performance ({coach_score}/10) — Excellent discovery, clear opportunity identification, professional close.")
                elif coach_score >= 6:
                    st.warning(f"\u26a1 Good performance ({coach_score}/10) — Solid call. Improve upsell flagging and closing warmth.")
                elif coach_score >= 4:
                    st.warning(f"\U0001f4a1 Moderate performance ({coach_score}/10) — Ask more open-ended discovery questions.")
                else:
                    st.error(f"\u274c Needs improvement ({coach_score}/10) — Focus on active listening and structured qualification.")
        else:
            st.info("Coach score not yet available for this call.")


# ── Role-specific summary header ────────────────────────────────────────────
if role == "Sales Manager":
    st.subheader("Team Coaching Snapshot")
    team_view = (
        calls_df.groupby("Prospect_Name", as_index=False)
        .agg(
            Calls=("Call_ID", "count"),
            Avg_Coach_Score=("Coach_Score", "mean"),
            Upsells=("Upsell_Detected", "sum"),
        )
        .sort_values(by=["Avg_Coach_Score", "Upsells"], ascending=[False, False])
    )
    team_view["Avg_Coach_Score"] = team_view["Avg_Coach_Score"].round(1)
    st.dataframe(team_view, width="stretch")
else:
    below_8 = calls_df[calls_df["Coach_Score"] < 8]
    if below_8.empty:
        st.success("All recent calls scoring 8+. Great work.")
    else:
        st.info(f"{len(below_8)} call(s) below score 8 — review pipeline steps below.")

st.divider()
st.subheader("Per-call Sequential Pipeline")

import pandas as pd  # noqa: E402 — required here to satisfy type hint in inner function

for idx, row in calls_df.iterrows():
    prospect = str(row.get("Prospect_Name", "Unknown Prospect"))
    call_id = str(row.get("Call_ID", f"call-{idx + 1}"))
    stage = str(row.get("Pipeline_Stage", "Received"))
    with st.expander(f"{prospect} | {call_id} | {stage}", expanded=(idx == calls_df.index[0])):
        render_pipeline_steps(row)

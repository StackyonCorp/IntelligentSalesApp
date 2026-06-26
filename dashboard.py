import streamlit as st

from sales_dashboard.common import init_page, load_filtered_calls, render_role_hint


init_page(
    page_title="Executive Overview",
    caption="Executive overview with role-based lens on performance, pipeline, and coaching outcomes.",
)

calls_df, role = load_filtered_calls()
render_role_hint(role)

if calls_df.empty:
    st.warning("No call records available yet. Use the Demo Control Center page to trigger a test event.")
    st.stop()

total_calls = int(len(calls_df))
upsells = int(calls_df["Upsell_Detected"].sum())
upsell_rate = (upsells / total_calls * 100) if total_calls else 0.0
avg_score = float(calls_df["Coach_Score"].mean()) if total_calls else 0.0
emails_ready = int(calls_df["Email_Draft"].str.strip().ne("").sum())

metric_cols = st.columns(5)
metric_cols[0].metric("Total Calls", total_calls)
metric_cols[1].metric("Upsell Opportunities", upsells)
metric_cols[2].metric("Upsell Rate", f"{upsell_rate:.1f}%")
metric_cols[3].metric("Avg Coach Score", f"{avg_score:.1f}")
metric_cols[4].metric("Email Drafts", emails_ready)

stage_counts = (
    calls_df.groupby("Pipeline_Stage", as_index=False)
    .size()
    .rename(columns={"size": "Calls"})
)

left, right = st.columns(2)
with left:
    st.subheader("Pipeline Health")
    st.bar_chart(stage_counts.set_index("Pipeline_Stage"), height=300)

with right:
    st.subheader("Coaching Distribution")
    score_counts = calls_df.groupby("Coach_Score", as_index=False).size().rename(columns={"size": "Calls"})
    st.bar_chart(score_counts.set_index("Coach_Score"), height=300)

if role == "Sales Manager":
    st.subheader("Manager Insights")
    manager_df = (
        calls_df.groupby("Prospect_Name", as_index=False)
        .agg(
            Calls=("Call_ID", "count"),
            Upsells=("Upsell_Detected", "sum"),
            Avg_Coach_Score=("Coach_Score", "mean"),
            Last_Call=("Call_ID", "last"),
        )
        .sort_values(by=["Upsells", "Calls", "Avg_Coach_Score"], ascending=[False, False, False])
    )
    manager_df["Avg_Coach_Score"] = manager_df["Avg_Coach_Score"].round(1)
    st.dataframe(manager_df, width="stretch")
else:
    st.subheader("Rep Action Queue")
    action_queue = calls_df[
        (calls_df["Email_Draft"].str.strip() == "")
        | (calls_df["Coach_Score"] < 7)
        | (~calls_df["Upsell_Detected"])
    ][["Call_ID", "Prospect_Name", "Pipeline_Stage", "Upsell_Detected", "Coach_Score", "Email_Draft"]]
    if action_queue.empty:
        st.success("No pending actions. Great execution.")
    else:
        st.dataframe(action_queue, width="stretch")

st.subheader("Recent Calls")
st.dataframe(
    calls_df[[
        "Call_ID",
        "Prospect_Name",
        "Pipeline_Stage",
        "Upsell_Detected",
        "Coach_Score",
        "Email_Draft",
    ]].head(30),
    width="stretch",
)

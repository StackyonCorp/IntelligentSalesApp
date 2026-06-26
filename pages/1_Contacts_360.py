import streamlit as st

from sales_dashboard.common import build_contacts_360, init_page, load_filtered_calls, render_role_hint


init_page(
    page_title="Contacts 360",
    caption="Contact-level account intelligence with priorities, latest interactions, and coaching context.",
)

calls_df, role = load_filtered_calls()
render_role_hint(role)

if calls_df.empty:
    st.warning("No call records available yet.")
    st.stop()

contacts_360 = build_contacts_360(calls_df)
if contacts_360.empty:
    st.warning("No contacts found after current filters.")
    st.stop()

selected_name = st.selectbox("Select contact", contacts_360["Prospect_Name"].tolist(), index=0)
selected = contacts_360[contacts_360["Prospect_Name"] == selected_name].iloc[0]

metric_cols = st.columns(5)
metric_cols[0].metric("Calls", int(selected["Calls"]))
metric_cols[1].metric("Upsells", int(selected["Upsells"]))
metric_cols[2].metric("Avg Coach", float(selected["Avg_Coach_Score"]))
metric_cols[3].metric("Best Coach", int(selected["Best_Coach_Score"]))
metric_cols[4].metric("Priority", str(selected["Priority"]))

left, right = st.columns(2)
with left:
    st.markdown("**Latest Transcript**")
    st.write(selected["Latest_Transcript"] or "No transcript available")
    st.markdown("**Latest Email Draft**")
    st.write(selected["Latest_Email_Draft"] or "No draft available")
with right:
    st.markdown("**Last Call ID**")
    st.write(selected["Last_Call_ID"])
    if str(selected["Latest_Recording_URL"]).strip():
        st.markdown("**Latest Recording**")
        st.audio(str(selected["Latest_Recording_URL"]))

st.markdown("**Portfolio Snapshot**")
view_cols = [
    "Prospect_Name",
    "Priority",
    "Calls",
    "Upsells",
    "Avg_Coach_Score",
    "Best_Coach_Score",
    "Last_Call_ID",
]

if role == "Sales Manager":
    st.dataframe(contacts_360[view_cols], width="stretch")
else:
    rep_view = contacts_360[contacts_360["Priority"].isin(["High", "Medium"])][view_cols]
    st.dataframe(rep_view, width="stretch")

import streamlit as st

from sales_dashboard.common import build_deals_board, init_page, load_filtered_calls, render_role_hint


init_page(
    page_title="Deals Board",
    caption="Kanban-style pipeline progression from discovery to closed won, with role-specific focus.",
)

calls_df, role = load_filtered_calls()
render_role_hint(role)

if calls_df.empty:
    st.warning("No calls available for deals analysis.")
    st.stop()

deals_df = build_deals_board(calls_df)

if role == "Sales Rep":
    st.info("Rep focus: prioritize Proposal and Closed Won follow-through.")
    deals_df = deals_df[deals_df["Stage"].isin(["Proposal", "Closed Won", "Qualified"])]

stage_chart_df = deals_df.groupby("Stage", as_index=False).size().rename(columns={"size": "Deals"})
if stage_chart_df.empty:
    st.info("No deals after current role/filter settings.")
    st.stop()

st.subheader("Stage Distribution")
st.bar_chart(stage_chart_df.set_index("Stage"), height=250)

st.subheader("Deals Board")
stages = ["Discovery", "Qualified", "Proposal", "Closed Won"]
cols = st.columns(len(stages))
for idx, stage in enumerate(stages):
    with cols[idx]:
        st.markdown(f"### {stage}")
        stage_deals = deals_df[deals_df["Stage"] == stage]
        if stage_deals.empty:
            st.caption("No deals")
        else:
            for _, deal in stage_deals.iterrows():
                st.markdown(
                    f"**{deal['Deal']}**  \n"
                    f"Calls: {int(deal['Calls'])}  \n"
                    f"Coach: {float(deal['Avg_Coach_Score']):.1f}  \n"
                    f"Last Call: {deal['Last_Call_ID']}"
                )
                st.divider()

st.markdown("**Deals Table**")
st.dataframe(
    deals_df[["Deal", "Stage", "Calls", "Upsell_Flagged", "Avg_Coach_Score", "Last_Call_ID"]],
    width="stretch",
)

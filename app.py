from pathlib import Path
import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st

DB_PATH = Path("data/churn.db")

st.set_page_config(
    page_title="Customer Churn Risk Dashboard",
    layout="wide"
)

@st.cache_data
def load_customers():
    if not DB_PATH.exists():
        st.error("Database not found. Run generate_data.py and build_database.py first.")
        st.stop()

    with sqlite3.connect(DB_PATH) as connection:
        customers = pd.read_sql_query("SELECT * FROM customers", connection)

    customers["signup_date"] = pd.to_datetime(customers["signup_date"])
    customers["churn_date"] = pd.to_datetime(customers["churn_date"])
    customers["churned"] = customers["churned"].astype(bool)

    return customers

def format_percent(value):
    return f"{value:.1f}%"

def filtered_table(data, search_text):
    if not search_text:
        return data

    search_text = search_text.lower().strip()

    return data[
        data.astype(str)
        .apply(lambda row: row.str.lower().str.contains(search_text).any(), axis=1)
    ]

customers = load_customers()

st.title("Customer Churn Risk Dashboard")
st.caption("A business view of churn risk, revenue exposure, support issues, and retention priorities.")

with st.sidebar:
    st.header("Filters")

    segment_filter = st.multiselect(
        "Customer Segment",
        sorted(customers["customer_segment"].unique()),
        default=sorted(customers["customer_segment"].unique())
    )

    plan_filter = st.multiselect(
        "Plan Type",
        sorted(customers["plan_type"].unique()),
        default=sorted(customers["plan_type"].unique())
    )

    contract_filter = st.multiselect(
        "Contract Type",
        sorted(customers["contract_type"].unique()),
        default=sorted(customers["contract_type"].unique())
    )

    risk_filter = st.multiselect(
        "Risk Level",
        ["Low", "Medium", "High"],
        default=["Low", "Medium", "High"]
    )

    status_filter = st.multiselect(
        "Customer Status",
        ["Active", "Churned"],
        default=["Active", "Churned"]
    )

    score_filter = st.slider("Risk Score", 0, 100, (0, 100))

status_values = {
    "Active": False,
    "Churned": True
}

selected_status = [status_values[status] for status in status_filter]

filtered = customers[
    customers["customer_segment"].isin(segment_filter)
    & customers["plan_type"].isin(plan_filter)
    & customers["contract_type"].isin(contract_filter)
    & customers["risk_level"].isin(risk_filter)
    & customers["churned"].isin(selected_status)
    & customers["churn_risk_score"].between(score_filter[0], score_filter[1])
].copy()

active_customers = filtered[~filtered["churned"]]
high_risk_active = active_customers[active_customers["risk_level"] == "High"]

customer_count = len(filtered)
churn_rate = filtered["churned"].mean() * 100 if customer_count else 0
monthly_revenue = active_customers["monthly_charge"].sum()
revenue_at_risk = high_risk_active["monthly_charge"].sum()
average_risk = filtered["churn_risk_score"].mean() if customer_count else 0

kpi_columns = st.columns(5)

with kpi_columns[0]:
    st.metric("Customers", f"{customer_count:,}")

with kpi_columns[1]:
    st.metric("Churn Rate", format_percent(churn_rate))

with kpi_columns[2]:
    st.metric("Monthly Revenue", f"${monthly_revenue:,.0f}")

with kpi_columns[3]:
    st.metric("Revenue at Risk", f"${revenue_at_risk:,.0f}")

with kpi_columns[4]:
    st.metric("Average Risk Score", f"{average_risk:.1f}")

st.divider()

left_column, right_column = st.columns([1.1, 0.9])

with left_column:
    segment_summary = (
        filtered.groupby("customer_segment")
        .agg(
            customers=("customer_id", "count"),
            churn_rate=("churned", "mean"),
            average_risk=("churn_risk_score", "mean")
        )
        .reset_index()
    )

    segment_summary["churn_rate"] *= 100

    fig = px.bar(
        segment_summary.sort_values("churn_rate"),
        x="churn_rate",
        y="customer_segment",
        orientation="h",
        title="Churn Rate by Customer Segment",
        hover_data=["customers", "average_risk"]
    )

    fig.update_layout(xaxis_title="Churn Rate", yaxis_title="")
    st.plotly_chart(fig, use_container_width=True)

with right_column:
    risk_summary = (
        filtered["risk_level"]
        .value_counts()
        .reindex(["Low", "Medium", "High"])
        .fillna(0)
        .reset_index()
    )

    risk_summary.columns = ["risk_level", "customers"]

    fig = px.pie(
        risk_summary,
        names="risk_level",
        values="customers",
        title="Customer Risk Breakdown",
        hole=0.45
    )

    st.plotly_chart(fig, use_container_width=True)

left_column, right_column = st.columns(2)

with left_column:
    contract_summary = (
        filtered.groupby("contract_type")
        .agg(
            customers=("customer_id", "count"),
            churn_rate=("churned", "mean"),
            average_risk=("churn_risk_score", "mean")
        )
        .reset_index()
    )

    contract_summary["churn_rate"] *= 100

    fig = px.bar(
        contract_summary.sort_values("churn_rate"),
        x="contract_type",
        y="churn_rate",
        title="Churn Rate by Contract Type",
        hover_data=["customers", "average_risk"]
    )

    fig.update_layout(xaxis_title="", yaxis_title="Churn Rate")
    st.plotly_chart(fig, use_container_width=True)

with right_column:
    plan_summary = (
        filtered.groupby("plan_type")
        .agg(
            customers=("customer_id", "count"),
            monthly_revenue=("monthly_charge", "sum"),
            churn_rate=("churned", "mean")
        )
        .reset_index()
    )

    plan_summary["churn_rate"] *= 100

    fig = px.bar(
        plan_summary.sort_values("monthly_revenue", ascending=False),
        x="plan_type",
        y="monthly_revenue",
        title="Monthly Revenue by Plan Type",
        hover_data=["customers", "churn_rate"]
    )

    fig.update_layout(xaxis_title="", yaxis_title="Monthly Revenue")
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Support and Satisfaction")

left_column, right_column = st.columns(2)

with left_column:
    support_data = filtered.copy()

    support_data["support_ticket_group"] = pd.cut(
        support_data["support_tickets"],
        bins=[-1, 0, 2, 4, 50],
        labels=["0", "1 to 2", "3 to 4", "5+"]
    )

    support_summary = (
        support_data.groupby("support_ticket_group", observed=False)
        .agg(
            customers=("customer_id", "count"),
            churn_rate=("churned", "mean"),
            average_risk=("churn_risk_score", "mean")
        )
        .reset_index()
    )

    support_summary["churn_rate"] *= 100

    fig = px.bar(
        support_summary,
        x="support_ticket_group",
        y="churn_rate",
        title="Churn Rate by Support Ticket Volume",
        hover_data=["customers", "average_risk"]
    )

    fig.update_layout(xaxis_title="Support Tickets", yaxis_title="Churn Rate")
    st.plotly_chart(fig, use_container_width=True)

with right_column:
    satisfaction_summary = (
        filtered.groupby("satisfaction_score")
        .agg(
            customers=("customer_id", "count"),
            churn_rate=("churned", "mean"),
            average_risk=("churn_risk_score", "mean")
        )
        .reset_index()
    )

    satisfaction_summary["churn_rate"] *= 100

    fig = px.line(
        satisfaction_summary,
        x="satisfaction_score",
        y="churn_rate",
        markers=True,
        title="Churn Rate by Satisfaction Score",
        hover_data=["customers", "average_risk"]
    )

    fig.update_layout(xaxis_title="Satisfaction Score", yaxis_title="Churn Rate")
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Retention Priority")

priority_customers = active_customers.sort_values(
    ["churn_risk_score", "monthly_charge", "support_tickets"],
    ascending=[False, False, False]
).copy()

priority_customers["estimated_annual_value"] = priority_customers["monthly_charge"] * 12

priority_columns = [
    "customer_id",
    "customer_segment",
    "plan_type",
    "contract_type",
    "monthly_charge",
    "estimated_annual_value",
    "tenure_months",
    "support_tickets",
    "late_payments",
    "satisfaction_score",
    "churn_risk_score",
    "risk_level"
]

st.dataframe(
    priority_customers[priority_columns].head(50),
    use_container_width=True,
    hide_index=True
)

st.subheader("Recommended Actions")

month_to_month_high = high_risk_active[high_risk_active["contract_type"] == "Month-to-Month"]
support_heavy = high_risk_active[high_risk_active["support_tickets"] >= 3]
low_satisfaction = high_risk_active[high_risk_active["satisfaction_score"] <= 2]

st.write(f"Prioritize {len(high_risk_active):,} active high-risk customers tied to ${revenue_at_risk:,.0f} in monthly recurring revenue.")
st.write(f"Offer annual contract incentives to {len(month_to_month_high):,} high-risk month-to-month customers.")
st.write(f"Escalate {len(support_heavy):,} high-risk customers with 3 or more support tickets.")
st.write(f"Review {len(low_satisfaction):,} high-risk customers with satisfaction scores of 2 or lower before renewal.")

st.subheader("Customer Records")

search = st.text_input("Search customers")

display_columns = [
    "customer_id",
    "region",
    "customer_segment",
    "plan_type",
    "contract_type",
    "payment_method",
    "monthly_charge",
    "tenure_months",
    "support_tickets",
    "late_payments",
    "satisfaction_score",
    "churn_risk_score",
    "risk_level",
    "churned"
]

records = filtered_table(filtered[display_columns], search)
records = records.sort_values("churn_risk_score", ascending=False)

st.dataframe(records, use_container_width=True, hide_index=True)

st.download_button(
    label="Download Customer Records",
    data=records.to_csv(index=False).encode("utf-8"),
    file_name="customer_records.csv",
    mime="text/csv"
)

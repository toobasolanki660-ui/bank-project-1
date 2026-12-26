import streamlit as st
import pandas as pd
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="Pro Bank Analytics",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom Dark Theme Styling (KPI Cards + Background)
st.markdown("""
    <style>
    .stApp {
        background-color: #0F172A;
        color: #F8FAFC;
    }
    div[data-testid="stMetric"] {
        background-color: #1E293B;
        border: 1px solid #334155;
        padding: 15px 20px;
        border-radius: 12px;
    }
    div[data-testid="stMetricValue"] {
        color: #38BDF8;
    }
    </style>
""", unsafe_allow_html=True)

# Title
st.title("Modern Bank Customers Dashboard")

# --- LOAD YOUR DATA HERE ---
# Replace with your actual CSV file name
df = pd.read_csv("messey_bank_customers.csv")

# Top KPI Metrics Row
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Total Clean Customers", len(df))
with col2:
    st.metric("Average Age", f"{df['Age'].mean():.1f} yrs")
with col3:
    st.metric("Unique Cities", df["City"].nunique())

st.markdown("---")

# Chart Section (Grouped Bar Chart instead of Sunburst)
st.subheader("City & Account Type Breakdown")

# Remove missing values and calculate counts cleanly
chart_df = (
    df.dropna(subset=["City", "Account Type"])
    .groupby(["City", "Account Type"])
    .size()
    .reset_index(name="Count")
)

fig_bar = px.bar(
    chart_df,
    x="City",
    y="Count",
    color="Account Type",
    barmode="group",  # Change to "stack" for a Stacked Bar Chart
    template="plotly_dark",
    color_discrete_sequence=["#0EA5E9", "#14B8A6", "#6366F1", "#F59E0B"]
)

fig_bar.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    xaxis_title="City",
    yaxis_title="Number of Customers",
    legend_title="Account Type",
    margin=dict(t=20, l=0, r=0, b=0),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
)

st.plotly_chart(fig_bar, use_container_width=True)

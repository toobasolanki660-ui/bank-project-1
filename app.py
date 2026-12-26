import streamlit as st
import pandas as pd
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="Bank Data Quality & Analytics",
    layout="wide"
)

# Dark Fintech Theme directly inside app.py
st.markdown("""
    <style>
    /* Poore app ka dark background */
    .stApp {
        background-color: #0F172A;
        color: #F8FAFC;
    }

    /* Headings aur labels */
    h1, h2, h3, label {
        color: #F8FAFC !important;
    }

    /* KPI Cards */
    div[data-testid="stMetric"] {
        background-color: #1E293B;
        border: 1px solid #334155;
        padding: 15px 20px;
        border-radius: 12px;
    }
    div[data-testid="stMetricLabel"] {
        color: #94A3B8 !important;
    }
    div[data-testid="stMetricValue"] {
        color: #38BDF8 !important;
    }

    /* File Uploader Box */
    section[data-testid="stFileUploaderDropzone"] {
        background-color: #1E293B !important;
        border: 1px dashed #38BDF8 !important;
        color: #F8FAFC !important;
    }
    section[data-testid="stFileUploaderDropzone"] * {
        color: #F8FAFC !important;
    }
    section[data-testid="stFileUploaderDropzone"] button {
        background-color: #0EA5E9 !important;
        color: #FFFFFF !important;
        border: none !important;
    }

    /* Info Box */
    div[data-testid="stAlert"] {
        background-color: #1E293B !important;
        border: 1px solid #38BDF8 !important;
        color: #F8FAFC !important;
    }
    div[data-testid="stAlert"] * {
        color: #F8FAFC !important;
    }
    </style>
""", unsafe_allow_html=True)

# Title
st.title("🏦 Bank Customer Data Quality & Analytics Dashboard")

# File Uploader
uploaded_file = st.file_uploader(
    "Upload CSV file (e.g., messy_bank_customers.csv)",
    type=["csv"]
)

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)

    # Column names se extra spaces hatana
    df.columns = df.columns.str.strip()

    # Auto-detect columns (taake KeyError na aaye)
    city_col = next((c for c in df.columns if "city" in c.lower()), None)
    age_col = next((c for c in df.columns if "age" in c.lower()), None)
    acc_col = next((c for c in df.columns if "account" in c.lower()), None)

    # Top KPI Metrics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Clean Customers", len(df))
    with col2:
        if age_col:
            avg_age = pd.to_numeric(df[age_col], errors="coerce").mean()
            st.metric("Average Age", f"{avg_age:.1f} yrs")
        else:
            st.metric("Average Age", "N/A")
    with col3:
        if city_col:
            st.metric("Unique Cities", df[city_col].nunique())
        else:
            st.metric("Unique Cities", "N/A")

    st.markdown("---")

    # Charts Section
    fintech_colors = ["#0EA5E9", "#14B8A6", "#6366F1", "#F59E0B", "#EC4899"]

    if city_col and acc_col:
        st.subheader("City & Account Type Breakdown")
        chart_df = (
            df.dropna(subset=[city_col, acc_col])
            .groupby([city_col, acc_col])
            .size()
            .reset_index(name="Count")
        )
        fig_bar = px.bar(
            chart_df,
            x=city_col,
            y="Count",
            color=acc_col,
            barmode="group",
            template="plotly_dark",
            color_discrete_sequence=fintech_colors
        )
        fig_bar.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=20, l=0, r=0, b=0),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            )
        )
        st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.warning(f"Columns detected in your CSV: {df.columns.tolist()}")

    # Age Distribution Chart (Fixed closing bracket)
    if age_col:
        st.subheader("Age Distribution")
        fig_age = px.histogram(
            df,
            x=age_col,
            nbins=20,
            template="plotly_dark",
            color_discrete_sequence=["#14B8A6"]
        )
        fig_age.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=20, l=0, r=0, b=0)
        )
        st.plotly_chart(fig_age, use_container_width=True)

else:
    st.markdown(
        """
        <div style="
            background-color: #1E293B;
            border: 1px solid #38BDF8;
            border-radius: 10px;
            padding: 16px 20px;
            color: #F8FAFC;
            font-size: 16px;
            margin-top: 10px;
        ">
            ℹ️ Upar apni CSV file upload karein dashboard dekhne ke liye.
        </div>
        """,
        unsafe_allow_html=True
    )

import streamlit as st
import pandas as pd
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="Bank Data Quality & Analytics",
    layout="wide"
)

# Clean Light Theme Styling inside app.py
st.markdown("""
    <style>
    .stApp {
        background-color: #F8FAFC;
        color: #0F172A;
    }
    h1, h2, h3, label {
        color: #0F172A !important;
    }
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        padding: 16px 20px;
        border-radius: 12px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
    }
    div[data-testid="stMetricLabel"] {
        color: #475569 !important;
        font-weight: 600;
    }
    div[data-testid="stMetricValue"] {
        color: #0284C7 !important;
        font-weight: 700;
    }
    section[data-testid="stFileUploaderDropzone"] {
        background-color: #FFFFFF !important;
        border: 1.5px dashed #0284C7 !important;
        border-radius: 12px;
    }
    section[data-testid="stFileUploaderDropzone"] * {
        color: #0F172A !important;
    }
    section[data-testid="stFileUploaderDropzone"] button {
        background-color: #0284C7 !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 8px;
    }
    div[data-testid="stAlert"] {
        background-color: #EFF6FF !important;
        border: 1px solid #93C5FD !important;
        color: #0F172A !important;
        border-radius: 10px;
    }
    div[data-testid="stAlert"] * {
        color: #0F172A !important;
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
    raw_df = pd.read_csv(uploaded_file)

    # 1. Data Cleaning
    df = raw_df.copy()
    df.columns = df.columns.str.strip()
    df = df.drop_duplicates().copy()

    city_col = next((c for c in df.columns if "city" in c.lower()), None)
    age_col = next((c for c in df.columns if "age" in c.lower()), None)
    acc_col = next((c for c in df.columns if "account" in c.lower()), None)

    if city_col:
        df[city_col] = df[city_col].astype(str).str.strip().str.title()
        df.loc[df[city_col].isin(["", "Nan", "None", "Null"]), city_col] = pd.NA

    if acc_col:
        df[acc_col] = df[acc_col].astype(str).str.strip().str.title()
        df.loc[df[acc_col].isin(["", "Nan", "None", "Null"]), acc_col] = pd.NA

    if age_col:
        df[age_col] = pd.to_numeric(df[age_col], errors="coerce")
        df.loc[(df[age_col] < 18) | (df[age_col] > 100), age_col] = pd.NA

    # Top KPI Metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Clean Customers", len(df))
    with col2:
        if age_col and df[age_col].notna().any():
            st.metric("Average Age", f"{df[age_col].mean():.1f} yrs")
        else:
            st.metric("Average Age", "N/A")
    with col3:
        if city_col:
            st.metric("Unique Cities", df[city_col].nunique(dropna=True))
        else:
            st.metric("Unique Cities", "N/A")
    with col4:
        st.metric("Removed Duplicates", len(raw_df) - len(df))

    st.markdown("---")

    light_palette = ["#0284C7", "#0D9488", "#4F46E5", "#D97706", "#E11D48"]

    # Row 1: Chart 1 (City & Account Type) & Chart 2 (Account Type Donut)
    c1, c2 = st.columns([2, 1])

    with c1:
        if city_col and acc_col:
            st.subheader("1. City & Account Type Breakdown")
            chart_df = (
                df.dropna(subset=[city_col, acc_col])
                .groupby([city_col, acc_col])
                .size()
                .reset_index(name="Count")
            )
            fig1 = px.bar(
                chart_df,
                x=city_col,
                y="Count",
                color=acc_col,
                barmode="group",
                template="plotly_white",
                color_discrete_sequence=light_palette
            )
            fig1.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(t=20, l=0, r=0, b=0),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            st.plotly_chart(fig1, use_container_width=True)

    with c2:
        if acc_col:
            st.subheader("2. Account Type Share")
            acc_df = df.dropna(subset=[acc_col])[acc_col].value_counts().reset_index()
            acc_df.columns = [acc_col, "Count"]
            fig2 = px.pie(
                acc_df,
                names=acc_col,
                values="Count",
                hole=0.52,
                template="plotly_white",
                color_discrete_sequence=light_palette
            )
            fig2.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(t=20, l=0, r=0, b=0)
            )
            st.plotly_chart(fig2, use_container_width=True)

    st.markdown("---")

    # Row 2: Chart 3 (Top Cities) & Chart 4 (Average Age by City)
    c3, c4 = st.columns(2)

    with c3:
        if city_col:
            st.subheader("3. Customers by City")
            city_df = df.dropna(subset=[city_col])[city_col].value_counts().reset_index()
            city_df.columns = [city_col, "Customers"]
            fig3 = px.bar(
                city_df,
                x="Customers",
                y=city_col,
                orientation="h",
                template="plotly_white",
                color_discrete_sequence=["#0284C7"]
            )
            fig3.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                yaxis={"categoryorder": "total ascending"},
                margin=dict(t=20, l=0, r=0, b=0)
            )
            st.plotly_chart(fig3, use_container_width=True)

    with c4:
        if city_col and age_col:
            st.subheader("4. Average Age by City")
            age_city_df = (
                df.dropna(subset=[city_col, age_col])
                .groupby(city_col)[age_col]
                .mean()
                .round(1)
                .reset_index(name="Avg Age")
            )
            fig4 = px.bar(
                age_city_df,
                x=city_col,
                y="Avg Age",
                template="plotly_white",
                color_discrete_sequence=["#0D9488"]
            )
            fig4.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(t=20, l=0, r=0, b=0)
            )
            st.plotly_chart(fig4, use_container_width=True)

    st.markdown("---")

    # Row 3: Chart 5 (Age Distribution)
    if age_col:
        st.subheader("5. Age Distribution")
        fig5 = px.histogram(
            df.dropna(subset=[age_col]),
            x=age_col,
            nbins=20,
            template="plotly_white",
            color_discrete_sequence=["#4F46E5"]
        )
        fig5.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=20, l=0, r=0, b=0)
        )
        st.plotly_chart(fig5, use_container_width=True)

    st.markdown("---")

    # Clean Data Table + Download Button
    st.subheader("🧹 Clean Data Preview")
    st.dataframe(df, use_container_width=True, height=350)

    clean_csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download Clean CSV",
        data=clean_csv,
        file_name="clean_bank_customers.csv",
        mime="text/csv"
    )

else:
    st.info("Upar apni CSV file upload karein dashboard aur clean data dekhne ke liye.")

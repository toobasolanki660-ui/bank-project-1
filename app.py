import streamlit as st
import pandas as pd
import numpy as np
import re

st.set_page_config(page_title="Bank Data Quality & Analytics", layout="wide")
st.title("🏦 Bank Customer Data Quality & Analytics Dashboard")

uploaded_file = st.file_uploader("Upload CSV file (e.g., messy_bank_customers.csv)", type=["csv"])

if uploaded_file is not None:
    raw_df = pd.read_csv(uploaded_file)
    
    # Tabs for clean UI
    tab1, tab2, tab3 = st.tabs(["1. Raw Data Audit", "2. Automated Cleaning", "3. Visualizations"])

    # --- TAB 1: RAW DATA ---
    with tab1:
        st.subheader("Raw Dataset Overview")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Rows", len(raw_df))
        c2.metric("Total Columns", len(raw_df.columns))
        c3.metric("Duplicate Rows", raw_df.duplicated().sum())
        c4.metric("Missing Cells", int(raw_df.isna().sum().sum()))
        
        st.write("**Missing Values per Column:**")
        st.dataframe(raw_df.isna().sum().rename("Missing Count"))
        
        st.write("**Sample Rows:**")
        st.dataframe(raw_df.head(15))

    # --- CLEANING FUNCTION ---
    def clean_data(df):
        df = df.copy()
        # 1. Remove duplicates
        df = df.drop_duplicates()

        # 2. Clean text columns (city, account_type)
        for col in ["city", "account_type"]:
            if col in df.columns:
                df[col] = df[col].astype(str).str.strip().str.title()
                df[col] = df[col].replace({"Nan": "Unknown", "None": "Unknown"})

        # 3. Standardize gender
        if "gender" in df.columns:
            g = df["gender"].astype(str).str.strip().str.lower()
            df["gender"] = g.map({
                "m": "Male", "male": "Male",
                "f": "Female", "female": "Female"
            }).fillna("Unknown")

        # 4. Fix age outliers (18 to 100)
        if "age" in df.columns:
            df["age"] = pd.to_numeric(df["age"], errors="coerce")
            valid_median = df.loc[(df["age"] >= 18) & (df["age"] <= 100), "age"].median()
            df.loc[(df["age"] < 18) | (df["age"] > 100) | (df["age"].isna()), "age"] = valid_median
            df["age"] = df["age"].round().astype(int)

        # 5. Clean currency/monthly column if present
        for col in df.columns:
            if "monthly" in col.lower() or "income" in col.lower() or "salary" in col.lower():
                cleaned_vals = (
                    df[col].astype(str)
                    .str.replace(r"[^\d.]", "", regex=True)
                )
                df[col] = pd.to_numeric(cleaned_vals, errors="coerce")
                df[col] = df[col].fillna(df[col].median())

        # 6. Standardize dates
        if "account_open_date" in df.columns:
            df["account_open_date"] = pd.to_datetime(
                df["account_open_date"], errors="coerce", format="mixed"
            ).dt.strftime("%Y-%m-%d").fillna("Unknown")

        return df

    cleaned_df = clean_data(raw_df)

    # --- TAB 2: CLEANED DATA ---
    with tab2:
        st.subheader("Cleaned Dataset Summary")
        c1, c2, c3 = st.columns(3)
        c1.metric("Rows After Dedup", len(cleaned_df))
        c2.metric("Duplicates Removed", len(raw_df) - len(cleaned_df))
        c3.metric("Remaining Missing Cells", int(cleaned_df.isna().sum().sum()))

        st.dataframe(cleaned_df.head(15))

        csv_bytes = cleaned_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Download Cleaned CSV",
            data=csv_bytes,
            file_name="cleaned_bank_customers.csv",
            mime="text/csv"
        )

    # --- TAB 3: VISUALIZATIONS ---
    with tab3:
        st.subheader("Interactive Insights (Cleaned Data)")
        
        col_left, col_right = st.columns(2)
        with col_left:
            if "city" in cleaned_df.columns:
                st.write("**Customers by City**")
                st.bar_chart(cleaned_df["city"].value_counts())

        with col_right:
            if "account_type" in cleaned_df.columns:
                st.write("**Customers by Account Type**")
                st.bar_chart(cleaned_df["account_type"].value_counts())

        if "age" in cleaned_df.columns:
            st.write("**Age Distribution (Outliers Fixed)**")
            age_counts = cleaned_df["age"].value_counts().sort_index()
            st.area_chart(age_counts)

        num_cols = cleaned_df.select_dtypes(include=[np.number]).columns.tolist()
        if len(num_cols) >= 2:
            st.write("**Compare Two Numeric Columns**")
            x_col = st.selectbox("X-Axis", num_cols, index=0)
            y_col = st.selectbox("Y-Axis", num_cols, index=1)
            st.scatter_chart(cleaned_df[[x_col, y_col]].dropna(), x=x_col, y=y_col)
else:
    st.info("Upar apni CSV file upload karein dashboard dekhne ke liye.")

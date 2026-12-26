import streamlit as st
import pandas as pd
import plotly.express as px

# Wide layout aur page title
st.set_page_config(page_title="Pro Bank Analytics", layout="wide")
st.title("Modern Bank Customers Dashboard")

# Data load & basic cleaning
df = pd.read_csv("messy_bank_customers.csv")
df['city'] = df['city'].astype(str).str.strip().str.title()
df['gender'] = df['gender'].astype(str).str.strip().str.title()
df = df[(df['age'] >= 18) & (df['age'] <= 90)]  # Outliers hatana

# Top KPI Cards (Columns mein)
col1, col2, col3 = st.columns(3)
col1.metric("Total Clean Customers", len(df))
col2.metric("Average Age", f"{df['age'].mean():.1f} yrs")
col3.metric("Unique Cities", df['city'].nunique())

# Unique Graphs Side-by-Side
g1, g2 = st.columns(2)

with g1:
    st.subheader("City & Account Type Breakdown (Sunburst)")
    fig_sun = px.sunburst(
        df, 
        path=['city', 'account_type', 'gender'], 
        color='city',
        template="plotly_dark"
    )
    st.plotly_chart(fig_sun, use_container_width=True)

with g2:
    st.subheader("Age Distribution by Account Type (Violin Plot)")
    fig_violin = px.violin(
        df, 
        y="age", 
        x="account_type", 
        color="gender", 
        box=True, 
        template="plotly_dark"
    )
    st.plotly_chart(fig_violin, use_container_width=True)

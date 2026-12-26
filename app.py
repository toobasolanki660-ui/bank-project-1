import streamlit as st
import pandas as pd
import glob

st.set_page_config(page_title="Bank Project", layout="wide")
st.title("Bank Customers Dashboard")

files = glob.glob("*.csv") + glob.glob("*.csv.gz")
if not files:
    st.error("No CSV file found")
    st.stop()

file = st.selectbox("Select a file", files)
df = pd.read_csv(file)

st.subheader("First rows of data")
st.dataframe(df.head(20))

col1, col2 = st.columns(2)
col1.metric("Total Rows", len(df))
col2.metric("Total Columns", len(df.columns))

st.subheader("Summary of numbers")
st.dataframe(df.describe(include="all").transpose())

numeric_cols = df.select_dtypes(include="number").columns.tolist()
text_cols = df.select_dtypes(exclude="number").columns.tolist()

if numeric_cols:
    st.subheader("Graph 1: Number Column")
    num_col = st.selectbox("Select a number column", numeric_cols)
    chart_data = pd.cut(df[num_col].dropna(), bins=10).value_counts().sort_index()
    chart_data.index = chart_data.index.astype(str)
    st.bar_chart(chart_data)

if len(numeric_cols) >= 2:
    st.subheader("Graph 2: Compare Two Columns")
    x_col = st.selectbox("Select first column", numeric_cols, index=0)
    y_col = st.selectbox("Select second column", numeric_cols, index=1)
    st.scatter_chart(df, x=x_col, y=y_col)

if text_cols:
    st.subheader("Graph 3: Category Column")
    cat_col = st.selectbox("Select a category column", text_cols)
    st.bar_chart(df[cat_col].value_counts().head(10))

import pandas as pd
import numpy as np
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Loan Default Risk Dashboard", page_icon="🏦", layout="wide")

DATA_FILE = "loan_clean_csv.gz"  # same file name as uploaded to GitHub

USECOLS = [
    "loan_amnt", "term", "int_rate", "installment", "grade", "sub_grade",
    "emp_length", "home_ownership", "annual_inc", "verification_status",
    "issue_d", "loan_status", "purpose", "dti", "revol_util", "open_acc",
    "total_acc", "mort_acc", "application_type",
]

NAVY, RED, GOLD = "#12355B", "#C0392B", "#D4A017"

st.markdown("""
<style>
.block-container {padding-top: 2.5rem;}
.banner {background: linear-gradient(110deg,#0B1F36,#12355B); color:white; padding:26px 30px;
         border-radius:14px; border-bottom:4px solid #D4A017; margin-bottom:18px;}
.banner h1 {color:white; margin:0; padding:0; font-size:2rem;}
.banner p {margin:6px 0 0; opacity:.85;}
</style>
""", unsafe_allow_html=True)


@st.cache_data(show_spinner="Loading data...")
def load_data():
    df = pd.read_csv(DATA_FILE, usecols=USECOLS)
    for c in df.select_dtypes(include=["object", "string"]).columns:
        df[c] = df[c].str.strip()
    df["term"] = df["term"].astype(str).str.extract(r"(\d+)")[0].astype(int)
    df["issue_year"] = df["issue_d"].astype(str).str.extract(r"(\d{4})")[0].astype(float)
    df["loan_default"] = (df["loan_status"] == "Charged Off").astype(int)

import streamlit as st
import pandas as pd
import glob

st.set_page_config(page_title="Bank Project", layout="wide")
st.title("Bank Customers Dashboard")
st.write("App chal gayi hai!")

files = glob.glob("*.csv") + glob.glob("*.csv.gz")
st.write("GitHub par mili files:", files)

if not files:
    st.error("Koi CSV file nahi mili")
    st.stop()

file = st.selectbox("File chuno", files)
df = pd.read_csv(file)

st.subheader("Data ki pehli lines")
st.dataframe(df.head(20))

st.write("Total rows:", len(df))
st.write("Total columns:", len(df.columns))
st.write("Columns:", list(df.columns))

st.subheader("Numbers ka khulasa")
st.dataframe(df.describe(include="all").transpose())

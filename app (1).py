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


@st.cache_data(show_spinner="Loading data...")
def load_data():
    df = pd.read_csv(DATA_FILE, usecols=USECOLS)
    for c in df.select_dtypes(include=["object", "string"]).columns:
        df[c] = df[c].str.strip()
    df["term"] = df["term"].astype(str).str.extract(r"(\d+)")[0].astype(int)
    df["issue_year"] = pd.to_datetime(df["issue_d"], format="%b-%Y", errors="coerce").dt.year
    df["loan_default"] = (df["loan_status"] == "Charged Off").astype(int)
    df["purpose"] = df["purpose"].str.replace("_", " ").str.title()
    df["income_group"] = pd.qcut(
        df["annual_inc"], 4, labels=["Low", "Medium", "High", "Very High"]
    )
    return df.drop(columns=["issue_d"])


df = load_data()

# ---------------- Sidebar filters ----------------
st.sidebar.header("Filters")
years = sorted(df["issue_year"].dropna().astype(int).unique())
yr = st.sidebar.slider("Issue year", min(years), max(years), (min(years), max(years)))
grades = st.sidebar.multiselect("Grade", sorted(df["grade"].unique()), default=sorted(df["grade"].unique()))
terms = st.sidebar.multiselect("Term (months)", [36, 60], default=[36, 60])
purposes = st.sidebar.multiselect("Purpose", sorted(df["purpose"].unique()), default=sorted(df["purpose"].unique()))
homes = st.sidebar.multiselect("Home ownership", sorted(df["home_ownership"].unique()), default=sorted(df["home_ownership"].unique()))

f = df[
    df["issue_year"].between(*yr)
    & df["grade"].isin(grades)
    & df["term"].isin(terms)
    & df["purpose"].isin(purposes)
    & df["home_ownership"].isin(homes)
]

st.title("🏦 Loan Default Risk Dashboard")
st.caption("Lending Club loan data | Python, pandas and Plotly only (no machine learning)")

if f.empty:
    st.warning("No data for the selected filters. Please widen your selection.")
    st.stop()

# ---------------- KPIs ----------------
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Loans", f"{len(f):,}")
k2.metric("Default Rate", f"{f['loan_default'].mean() * 100:.1f}%")
k3.metric("Avg Loan Amount", f"${f['loan_amnt'].mean():,.0f}")
k4.metric("Avg Interest Rate", f"{f['int_rate'].mean():.2f}%")
k5.metric("Avg Annual Income", f"${f['annual_inc'].mean():,.0f}")

st.divider()


def default_rate(col):
    out = f.groupby(col, observed=True)["loan_default"].agg(["mean", "count"]).reset_index()
    out["default_rate_%"] = (out["mean"] * 100).round(2)
    return out


tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Risk Drivers", "Borrower Profile", "Data"])

with tab1:
    c1, c2 = st.columns(2)
    s = f["loan_status"].value_counts().reset_index()
    s.columns = ["loan_status", "count"]
    c1.plotly_chart(px.pie(s, names="loan_status", values="count", hole=0.45,
                           title="Fully Paid vs Charged Off"), use_container_width=True)
    t = f.groupby("issue_year")["loan_amnt"].sum().reset_index()
    c2.plotly_chart(px.line(t, x="issue_year", y="loan_amnt", markers=True,
                            title="Total Loan Amount Issued by Year"), use_container_width=True)
    y = default_rate("issue_year")
    st.plotly_chart(px.line(y, x="issue_year", y="default_rate_%", markers=True,
                            title="Default Rate by Year (%)"), use_container_width=True)

with tab2:
    c1, c2 = st.columns(2)
    g = default_rate("grade")
    c1.plotly_chart(px.bar(g, x="grade", y="default_rate_%", color="default_rate_%",
                           title="Default Rate by Grade (%)"), use_container_width=True)
    i = f.groupby("grade")["int_rate"].mean().reset_index()
    c2.plotly_chart(px.bar(i, x="grade", y="int_rate", title="Average Interest Rate by Grade (%)"),
                    use_container_width=True)
    p = default_rate("purpose").sort_values("default_rate_%")
    st.plotly_chart(px.bar(p, x="default_rate_%", y="purpose", orientation="h",
                           title="Default Rate by Loan Purpose (%)"), use_container_width=True)
    c3, c4 = st.columns(2)
    c3.plotly_chart(px.bar(default_rate("term"), x="term", y="default_rate_%",
                           title="Default Rate by Term (%)"), use_container_width=True)
    c4.plotly_chart(px.bar(default_rate("verification_status"), x="verification_status",
                           y="default_rate_%", title="Default Rate by Verification Status (%)"),
                    use_container_width=True)

with tab3:
    c1, c2 = st.columns(2)
    c1.plotly_chart(px.bar(default_rate("income_group"), x="income_group", y="default_rate_%",
                           title="Default Rate by Income Group (%)"), use_container_width=True)
    c2.plotly_chart(px.bar(default_rate("home_ownership"), x="home_ownership", y="default_rate_%",
                           title="Default Rate by Home Ownership (%)"), use_container_width=True)
    sample = f.sample(min(len(f), 20000), random_state=1)
    c3, c4 = st.columns(2)
    c3.plotly_chart(px.box(sample, x="loan_status", y="dti", title="DTI vs Loan Status"),
                    use_container_width=True)
    c4.plotly_chart(px.box(sample, x="loan_status", y="revol_util", title="Revolving Utilization vs Loan Status"),
                    use_container_width=True)
    num = f.select_dtypes(include=np.number).drop(columns=["issue_year"]).corr().round(2)
    st.plotly_chart(px.imshow(num, text_auto=True, aspect="auto", color_continuous_scale="RdBu_r",
                              title="Correlation Heatmap"), use_container_width=True)

with tab4:
    st.write(f"Showing 1,000 of {len(f):,} filtered rows")
    st.dataframe(f.head(1000), use_container_width=True)
    st.download_button("Download filtered data (CSV)", f.to_csv(index=False).encode("utf-8"),
                       "filtered_loans.csv", "text/csv")

st.divider()
st.markdown("**Key takeaway:** default risk rises sharply as loan grade falls from A to G, and 60-month loans default more than 36-month loans. Use the filters on the left to explore.")

import streamlit as st
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor
import matplotlib.pyplot as plt
import seaborn as sns
from system_documentation import show_documentation

# === PAGE CONFIG AND NAVIGATION ===
st.set_page_config(page_title="AI Risk Intelligence Dashboard", layout="wide")
st.sidebar.header("Navigation")
page = st.sidebar.radio("Go to", ["Risk Dashboard", "System Documentation"])
if page == "System Documentation":
    show_documentation()
    st.stop()

# === HEADER ===
# BUG-007: Corrected title typo.
st.title("📊 AI-Powered Business Risk Intelligence Dashboard (2025)")
st.markdown("""
Welcome to the **AI-Powered Business Risk Intelligence Dashboard**.
Detect anomalies in datasets using **Isolation Forest** and **Local Outlier Factor (LOF)**.

👉 Upload your own dataset (`CSV`) or choose a sample dataset.
👉 Explore anomalies with interactive visualizations.

Anomalies are unusual records, not proof of fraud.
""")

# === DATASET SELECTION ===
st.subheader("📂 Select Dataset")
dataset_choice = st.radio("Choose a dataset:", ["Upload CSV", "Sample: Fraud", "Sample: Transactions", "Sample: IoT"])

if dataset_choice == "Upload CSV":
    uploaded_file = st.file_uploader("Upload CSV file", type="csv")
    if uploaded_file is None:
        st.info("Please upload a CSV file to continue.")
        st.stop()
    # BUG-002: Handle unreadable and malformed CSV files.
    try:
        df = pd.read_csv(uploaded_file, on_bad_lines="error")
    except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeError, OSError, ValueError):
        st.error("Unable to read this CSV. Please upload a valid, non-empty UTF-8 CSV file.")
        st.stop()

    # BUG-003: Recognize date-like text columns without converting numeric timestamps.
    for column in df.select_dtypes(include=["object", "string"]).columns:
        name = str(column).lower()
        if any(word in name for word in ("date", "timestamp", "time")):
            values = df[column].dropna()
            if not values.empty and values.astype(str).str.contains(r"[-/]|T\d{2}:", regex=True).all():
                parsed = pd.to_datetime(df[column], errors="coerce", utc=True)
                if parsed.notna().sum() == len(values):
                    df[column] = parsed.dt.tz_convert(None)
else:
    rng = np.random.RandomState(42)
    if dataset_choice == "Sample: Fraud":
        df = pd.DataFrame({
            "transaction_amount": rng.normal(200, 50, 300),
            "transaction_time": rng.randint(0, 24, 300),
            "merchant_id": rng.randint(1, 20, 300)
        })
    elif dataset_choice == "Sample: Transactions":
        df = pd.DataFrame({
            "transaction_amount": rng.normal(100, 20, 400),
            "transaction_time": rng.randint(0, 24, 400),
            "merchant_id": rng.randint(1, 50, 400)
        })
    else:
        df = pd.DataFrame({
            "sensor_reading": rng.normal(75, 10, 250),
            "timestamp": rng.randint(0, 100, 250),
            "device_id": rng.randint(1, 30, 250)
        })

if df.empty:
    st.info("No data available. Please upload a CSV containing records.")
    st.stop()

# === DATA VALIDATION ===
# BUG-001: Check numerical features before fitting either model.
features = df.drop(columns=["Anomaly"], errors="ignore").select_dtypes(include=[np.number])
if features.shape[1] == 0:
    st.error("This dataset has no numerical features. Please upload a CSV with at least one numeric column.")
    st.stop()

# Reject non-finite numerical inputs rather than silently changing user data.
if not np.isfinite(features.to_numpy(dtype=float)).all():
    st.error("Numerical columns contain missing or infinite values. Please clean the CSV and upload it again.")
    st.stop()

# BUG-005: Require at least two records for meaningful model execution.
if len(df) < 2:
    st.error("Please provide at least two records for anomaly detection.")
    st.stop()

# === MODEL SETTINGS ===
st.sidebar.header("⚙️ Model Settings")
model_choice = st.sidebar.selectbox("Choose Model", ["Isolation Forest", "Local Outlier Factor"])
contamination = st.sidebar.slider("Contamination (%)", 1, 20, 5) / 100

if model_choice == "Isolation Forest":
    n_estimators = st.sidebar.slider("Number of Estimators", 50, 500, 100)
    model = IsolationForest(contamination=contamination, n_estimators=n_estimators, random_state=42)
else:
    max_neighbors = min(50, len(df) - 1)
    if max_neighbors == 1:
        n_neighbors = 1
        st.sidebar.caption("LOF neighbors: 1 (limited by dataset size)")
    else:
        n_neighbors = st.sidebar.slider("n_neighbors", 1, max_neighbors, min(20, max_neighbors))
    model = LocalOutlierFactor(n_neighbors=n_neighbors, contamination=contamination)

try:
    preds = model.fit_predict(features)
except (ValueError, TypeError, OverflowError):
    st.error("The selected model could not process this dataset. Check the numeric values and model settings.")
    st.stop()

df["Anomaly"] = np.where(preds == -1, "Yes", "No")

# === SUMMARY METRICS (UNFILTERED) ===
st.subheader("📊 Summary Metrics")
st.caption("Metrics and advanced insights describe the full analyzed dataset before filters are applied.")
total_rows = len(df)
anomalies = int((df["Anomaly"] == "Yes").sum())
anomaly_pct = anomalies / total_rows * 100
col1, col2, col3 = st.columns(3)
col1.metric("Total Records", total_rows)
col2.metric("Anomalies Detected", anomalies)
col3.metric("Anomaly %", f"{anomaly_pct:.2f}%")

# === ADVANCED INSIGHTS ===
st.subheader("🔍 Advanced Insights")
has_amount = "transaction_amount" in features.columns
has_time = "transaction_time" in df.columns

if has_amount:
    st.markdown("**Top 10 Anomalies by Transaction Amount**")
    st.dataframe(df[df["Anomaly"] == "Yes"].nlargest(10, "transaction_amount"))
if "merchant_id" in df.columns:
    st.markdown("**Merchant Risk Score (Anomalies per Merchant)**")
    merchant_risk = df.groupby("merchant_id")["Anomaly"].apply(lambda x: (x == "Yes").sum())
    st.dataframe(merchant_risk.sort_values(ascending=False).head(10))
if has_time:
    st.markdown("**Anomaly Heatmap by Transaction Time**")
    heatmap_data = df.pivot_table(index="transaction_time", columns="Anomaly", aggfunc="size", fill_value=0)
    if not heatmap_data.empty:
        fig, ax = plt.subplots(figsize=(8, 4))
        sns.heatmap(heatmap_data, annot=True, fmt="d", cmap="coolwarm", ax=ax)
        st.pyplot(fig)
        plt.close(fig)

# === INTERACTIVITY ===
st.subheader("🎛️ Interactivity")
# Use original dataset bounds so filters remain available even with no matches.
filtered = df.copy()
if "merchant_id" in df.columns:
    merchants = st.multiselect("Filter by Merchant ID", options=df["merchant_id"].dropna().unique())
    if merchants:
        filtered = filtered[filtered["merchant_id"].isin(merchants)]
if has_amount:
    low = float(df["transaction_amount"].min())
    high = float(df["transaction_amount"].max())
    if low < high:
        min_val, max_val = st.slider("Transaction Amount Range", low, high, (low, high))
        filtered = filtered[filtered["transaction_amount"].between(min_val, max_val)]
    else:
        st.caption(f"All transaction amounts are {low:g}.")

# BUG-003: Date ranges include the entire selected end day.
datetime_cols = df.select_dtypes(include=["datetime64[ns]", "datetimetz"]).columns.tolist()
if datetime_cols:
    date_col = st.selectbox("Select Date Column", datetime_cols)
    valid_dates = df[date_col].dropna()
    if not valid_dates.empty:
        min_date, max_date = valid_dates.min().date(), valid_dates.max().date()
        date_range = st.date_input("Date Range", (min_date, max_date), min_value=min_date, max_value=max_date)
        if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
            start_date, end_date = date_range
            filtered = filtered[filtered[date_col].dt.date.between(start_date, end_date)]
        else:
            st.info("Select both a start and an end date to apply the date filter.")
if "transaction_id" in df.columns:
    search_id = st.text_input("Search Transaction ID")
    if search_id:
        st.write(filtered[filtered["transaction_id"].astype(str) == search_id])

df = filtered
st.caption(f"Showing {len(df):,} of {total_rows:,} records after filters.")

# === VISUALIZATIONS ===
st.subheader("📈 Visualizations")
# BUG-006: Do not plot an empty filtered dataset.
if df.empty:
    st.warning("No records match your filters. Adjust the filters to see results.")
else:
    if has_time and has_amount:
        st.markdown("**Scatter Plot: Transaction Time vs Amount**")
        fig, ax = plt.subplots()
        normal = df[df["Anomaly"] == "No"]
        anomaly = df[df["Anomaly"] == "Yes"]
        ax.scatter(normal["transaction_time"], normal["transaction_amount"], c="blue", label="Normal", alpha=0.6)
        ax.scatter(anomaly["transaction_time"], anomaly["transaction_amount"], c="red", label="Anomaly", alpha=0.8)
        ax.set_xlabel("Transaction Time")
        ax.set_ylabel("Transaction Amount")
        ax.legend()
        st.pyplot(fig)
        plt.close(fig)
    if "merchant_id" in df.columns:
        st.markdown("**Bar Chart: Anomalies per Merchant**")
        counts = df[df["Anomaly"] == "Yes"]["merchant_id"].value_counts()
        if not counts.empty:
            fig, ax = plt.subplots()
            counts.plot(kind="bar", ax=ax, color="red")
            ax.set_ylabel("Number of Anomalies")
            ax.set_xlabel("Merchant ID")
            st.pyplot(fig)
            plt.close(fig)
    time_col = "transaction_time" if has_time else "timestamp" if "timestamp" in df.columns else None
    if time_col:
        st.markdown(f"**Line Chart: Anomalies over {time_col.replace('_', ' ').title()}**")
        time_series = df.groupby(time_col)["Anomaly"].apply(lambda x: (x == "Yes").sum())
        if not time_series.empty:
            fig, ax = plt.subplots()
            time_series.plot(ax=ax, marker="o", color="orange" if has_time else "green")
            ax.set_ylabel("Anomalies Count")
            ax.set_xlabel(time_col.replace("_", " ").title())
            st.pyplot(fig)
            plt.close(fig)
    # BUG-004: Align colors to the actual order of the plotted counts.
    st.markdown("**Pie Chart: Anomaly Distribution**")
    counts = df["Anomaly"].value_counts()
    colors = [{"No": "blue", "Yes": "red"}[label] for label in counts.index]
    fig, ax = plt.subplots()
    counts.plot.pie(autopct="%1.1f%%", colors=colors, ax=ax)
    ax.set_ylabel("")
    st.pyplot(fig)
    plt.close(fig)

# === RESULTS TABLE AND DOWNLOAD ===
st.subheader("📋 Full Results")
st.dataframe(df)
csv = df.to_csv(index=False).encode("utf-8")
st.download_button("⬇ Download Results", data=csv, file_name="anomaly_results.csv", mime="text/csv", disabled=df.empty)


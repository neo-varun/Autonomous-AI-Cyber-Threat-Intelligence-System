import streamlit as st
import pandas as pd
import os
import sys
import subprocess
import plotly.express as px
from streamlit_autorefresh import st_autorefresh

os.makedirs("data", exist_ok=True)

st.set_page_config(page_title="AI Cyber Threat Intelligence", layout="wide")

dashboard_file = "data/dashboard_data.csv"
dataset_file = "data/cyber_dataset.csv"

if not os.path.exists(dataset_file):
    subprocess.run([sys.executable, "consumer/dataset_generator.py"])

if not os.path.exists(dashboard_file):
    pd.DataFrame(
        columns=[
            "packet_size",
            "duration",
            "failed_logins",
            "unusual_ports",
            "requests",
            "threat_type",
            "prediction",
            "risk_score",
        ]
    ).to_csv(dashboard_file, index=False)

subprocess.Popen([sys.executable, "producer/producer.py"])

st.title("Autonomous AI Cyber Threat Intelligence")

st_autorefresh(interval=1000, key="refresh")

try:

    df = pd.read_csv(dashboard_file)

    latest_10 = df.head(10)

    col1, col2, col3 = st.columns(3)

    total_threats = len(df)

    malicious = len(df[df["prediction"] == 1])

    avg_risk = 0

    if len(df) > 0:
        avg_risk = round(df["risk_score"].mean(), 2)

    col1.metric("Total Events", total_threats)
    col2.metric("Malicious Threats", malicious)
    col3.metric("Average Risk Score", avg_risk)

    st.subheader("Live Threat Stream")

    st.dataframe(latest_10, width="stretch")

    if len(df) > 0:

        st.subheader("Threat Distribution")

        threat_counts = df["threat_type"].value_counts().reset_index()

        threat_counts.columns = ["Threat", "Count"]

        fig = px.bar(threat_counts, x="Threat", y="Count")

        st.plotly_chart(fig, width="stretch", key="threat_distribution_chart")

        st.subheader("Cumulative Risk Score")

        df_chart = latest_10.copy()

        df_chart["cumulative_risk"] = df_chart["risk_score"].cumsum()

        fig2 = px.line(df_chart, y="cumulative_risk", markers=True)

        st.plotly_chart(fig2, width="stretch", key="risk_score_chart")

except Exception as e:
    st.error(str(e))

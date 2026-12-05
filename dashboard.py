
import streamlit as st
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).parent
CSV_FILE = BASE_DIR / "website_traffic.csv"

st.set_page_config(
    page_title="Web Traffic Analytics",
    page_icon="📊",
    layout="wide"
)

# Load dataset
df = pd.read_csv(CSV_FILE)
df["timestamp"] = pd.to_datetime(df["timestamp"])
df = df.dropna()

# Title
st.title("📊 Web Traffic Analytics Dashboard")
st.write("Website User Journey and Behavior Analysis")

st.divider()

# Metrics
page_views = len(df)
visitors = df["user_id"].nunique()
sessions = df["session_id"].nunique()
avg_duration = df.groupby("session_id")[
    "duration_seconds"
].sum().mean()

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Page Views", page_views)
c2.metric("Unique Visitors", visitors)
c3.metric("Total Sessions", sessions)
c4.metric("Avg Session Duration", f"{avg_duration:.2f} sec")

st.divider()

# Page views
st.subheader("📈 Page Views Analysis")

views = df["page"].value_counts()
st.bar_chart(views)

# Session duration
st.subheader("⏱️ Session Duration Analysis")

duration = df.groupby("session_id")[
    "duration_seconds"
].sum()

st.bar_chart(duration)

# Drop-off analysis
st.subheader("🚪 Website Drop-off Points")

exit_pages = df.groupby("session_id").tail(1)
dropoffs = exit_pages["page"].value_counts()

st.bar_chart(dropoffs)

# User journey
st.subheader("🔄 User Journey Analysis")

journeys = []

for session_id, group in df.groupby("session_id"):
    pages = group.sort_values("timestamp")["page"].tolist()

    for i in range(len(pages) - 1):
        journeys.append(
            pages[i] + " → " + pages[i + 1]
        )

journey_data = pd.Series(journeys).value_counts()

st.dataframe(
    journey_data.rename("Transitions").reset_index().rename(
    columns={"index": "User Journey", "Transitions": "Transitions"}
),
    use_container_width=True
)

# Dataset
st.subheader("📋 Website Traffic Dataset")
st.dataframe(df, use_container_width=True)

st.success("Web Traffic Analysis Dashboard Loaded Successfully!")

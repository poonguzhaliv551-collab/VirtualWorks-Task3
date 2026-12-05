
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project folders
BASE_DIR = Path(__file__).parent
OUTPUT_DIR = BASE_DIR / "analysis_results"
OUTPUT_DIR.mkdir(exist_ok=True)

CSV_FILE = BASE_DIR / "website_traffic.csv"

# Create sample dataset if CSV does not exist
if not CSV_FILE.exists():
    data = [
        ["S1", "U1", "Home", "2026-12-01 10:00:00", 30],
        ["S1", "U1", "Products", "2026-12-01 10:00:30", 45],
        ["S1", "U1", "Pricing", "2026-12-01 10:01:15", 60],
        ["S2", "U2", "Home", "2026-12-01 11:00:00", 25],
        ["S2", "U2", "About Us", "2026-12-01 11:00:25", 40],
        ["S2", "U2", "Contact", "2026-12-01 11:01:05", 20],
        ["S3", "U3", "Home", "2026-12-01 12:00:00", 35],
        ["S3", "U3", "Products", "2026-12-01 12:00:35", 50],
        ["S3", "U3", "Blog", "2026-12-01 12:01:25", 55],
        ["S4", "U4", "Home", "2026-12-01 13:00:00", 30],
        ["S4", "U4", "Pricing", "2026-12-01 13:00:30", 70],
        ["S5", "U5", "Home", "2026-12-01 14:00:00", 20],
        ["S5", "U5", "Products", "2026-12-01 14:00:20", 45],
        ["S5", "U5", "Contact", "2026-12-01 14:01:05", 30],
        ["S6", "U6", "Home", "2026-12-01 15:00:00", 25],
        ["S6", "U6", "Blog", "2026-12-01 15:00:25", 40]
    ]

    df = pd.DataFrame(
        data,
        columns=["session_id", "user_id", "page",
                 "timestamp", "duration_seconds"]
    )

    df.to_csv(CSV_FILE, index=False)
    print("[SUCCESS] Sample traffic dataset created!")

# Load dataset
df = pd.read_csv(CSV_FILE)

# Validate required columns
required_columns = [
    "session_id", "user_id", "page",
    "timestamp", "duration_seconds"
]

if not all(col in df.columns for col in required_columns):
    raise ValueError("CSV file is missing required columns.")

# Clean data
df = df.dropna(subset=required_columns).copy()
df["timestamp"] = pd.to_datetime(df["timestamp"])
df["duration_seconds"] = pd.to_numeric(
    df["duration_seconds"], errors="coerce"
)
df = df.dropna(subset=["duration_seconds"])
df = df[df["duration_seconds"] >= 0]
df = df.sort_values(["session_id", "timestamp"])

# Page views
page_views = df["page"].value_counts()

# Session duration
session_duration = df.groupby("session_id")[
    "duration_seconds"
].sum()

# Average session duration
average_duration = session_duration.mean()

# Most viewed page
most_viewed_page = page_views.idxmax()

# Exit pages and drop-off points
exit_pages = df.groupby("session_id").tail(1)
dropoff_counts = exit_pages["page"].value_counts()

# User journey transitions
journeys = []

for session_id, group in df.groupby("session_id"):
    pages = group["page"].tolist()

    for i in range(len(pages) - 1):
        journeys.append(f"{pages[i]} -> {pages[i + 1]}")

journey_counts = pd.Series(journeys).value_counts()

# Display results
print("\n" + "=" * 45)
print("       WEB TRAFFIC ANALYTICS REPORT")
print("=" * 45)

print("\nTotal Page Views:", len(df))
print("Unique Visitors:", df["user_id"].nunique())
print("Total Sessions:", df["session_id"].nunique())
print("Average Session Duration:",
      round(average_duration, 2), "seconds")
print("Most Viewed Page:", most_viewed_page)

print("\nPAGE VIEWS")
print(page_views)

print("\nDROP-OFF POINTS")
print(dropoff_counts)

print("\nUSER JOURNEY")
print(journey_counts)

# Chart 1: Page Views
plt.figure(figsize=(8, 5))
page_views.plot(kind="bar")
plt.title("Website Page Views")
plt.xlabel("Pages")
plt.ylabel("Number of Views")
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "page_views.png")
plt.close()

# Chart 2: Session Duration
plt.figure(figsize=(8, 5))
session_duration.plot(kind="bar")
plt.title("Session Duration Analysis")
plt.xlabel("Session ID")
plt.ylabel("Duration (Seconds)")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "session_duration.png")
plt.close()

# Chart 3: Drop-off Points
plt.figure(figsize=(8, 5))
dropoff_counts.plot(kind="bar")
plt.title("Website Drop-off Points")
plt.xlabel("Exit Pages")
plt.ylabel("Number of Sessions")
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "dropoff_analysis.png")
plt.close()

# Save user journey
journey_counts.to_csv(
    OUTPUT_DIR / "user_journey.csv",
    header=["transition"]
)

# Save cleaned data
df.to_csv(OUTPUT_DIR / "cleaned_traffic_data.csv", index=False)

# Generate report
report = f"""
WEB TRAFFIC ANALYTICS REPORT
============================

Total Page Views: {len(df)}
Unique Visitors: {df['user_id'].nunique()}
Total Sessions: {df['session_id'].nunique()}

Average Session Duration:
{average_duration:.2f} seconds

Most Viewed Page:
{most_viewed_page}

PAGE VIEW ANALYSIS:
{page_views.to_string()}

DROP-OFF POINTS:
{dropoff_counts.to_string()}

USER JOURNEY:
{journey_counts.to_string()}

Analysis completed successfully!
"""

report_file = OUTPUT_DIR / "traffic_report.txt"
report_file.write_text(report, encoding="utf-8")

print("\n[SUCCESS] Charts generated!")
print("[SUCCESS] User journey analyzed!")
print("[SUCCESS] Report generated!")
print("[SUCCESS] Cleaned dataset saved!")

print("\nAll results saved in:", OUTPUT_DIR)
print("\nWEB TRAFFIC ANALYSIS COMPLETED!")

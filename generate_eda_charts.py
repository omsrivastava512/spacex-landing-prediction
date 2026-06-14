"""
SpaceX Landing Prediction — EDA Visualization & SQL Analysis
=============================================================
Generates 6 EDA charts from dataset_part_2.csv and runs 10 SQL queries
against Spacex.csv loaded into an in-memory SQLite database.
"""

import os
import pandas as pd
import matplotlib
# Agg backend so the script works headless (no GUI window pops up)
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import sqlite3

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
# Using raw strings to avoid backslash escaping issues on Windows paths
CHART_DIR = r"C:\Github\spacex-landing-prediction\charts"
os.makedirs(CHART_DIR, exist_ok=True)  # idempotent — safe to re-run

EDA_CSV_URL = (
    "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/"
    "IBM-DS0321EN-SkillsNetwork/datasets/dataset_part_2.csv"
)
SQL_CSV_URL = (
    "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/"
    "IBM-DS0321EN-SkillsNetwork/labs/module_2/data/Spacex.csv"
)

# White background + large labels per requirement (overriding system-level agent
# style because the user explicitly asked for white bg & readable labels)
plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.labelsize": 14,
    "axes.titlesize": 16,
    "xtick.labelsize": 12,
    "ytick.labelsize": 12,
    "legend.fontsize": 12,
    "savefig.dpi": 150,
    "savefig.bbox": "tight",
})

# ---------------------------------------------------------------------------
# Helper — save a seaborn FacetGrid or matplotlib Figure
# ---------------------------------------------------------------------------
def save_chart(fig_or_grid, filename):
    """Accepts either a FacetGrid (has .savefig) or a Figure object."""
    path = os.path.join(CHART_DIR, filename)
    fig_or_grid.savefig(path, dpi=150, bbox_inches="tight")
    # Close underlying figure to free memory; catplot returns FacetGrid
    plt.close("all")
    print(f"  [OK] Saved: {path}")


# ═══════════════════════════════════════════════════════════════════════════
# SECTION A: EDA Visualization Charts
# ═══════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("SECTION A: Generating EDA Charts")
print("=" * 60)

df = pd.read_csv(EDA_CSV_URL)
print(f"Loaded EDA dataset: {df.shape[0]} rows, {df.shape[1]} columns\n")

# --- Chart 1: Flight Number vs Launch Site (colored by Class) ---
print("1. Flight Number vs Launch Site...")
g1 = sns.catplot(
    y="LaunchSite", x="FlightNumber", hue="Class",
    data=df, aspect=3,
    # height left at default (≈5); aspect=3 gives ~15-inch width
)
g1.set(title="Flight Number vs Launch Site")
save_chart(g1, "eda_flight_vs_launchsite.png")

# --- Chart 2: Payload Mass vs Launch Site ---
print("2. Payload Mass vs Launch Site...")
g2 = sns.catplot(
    y="LaunchSite", x="PayloadMass", hue="Class",
    data=df, aspect=3,
)
g2.set(title="Payload Mass vs Launch Site")
save_chart(g2, "eda_payload_vs_launchsite.png")

# --- Chart 3: Success Rate by Orbit (bar chart) ---
print("3. Success Rate by Orbit...")
# .mean() on binary Class gives proportion of successes
success_by_orbit = df.groupby("Orbit")["Class"].mean().sort_values()
fig3, ax3 = plt.subplots(figsize=(12, 6))
success_by_orbit.plot(kind="bar", ax=ax3, color=sns.color_palette("viridis", len(success_by_orbit)))
ax3.set_title("Success Rate by Orbit Type")
ax3.set_ylabel("Success Rate")
ax3.set_xlabel("Orbit")
# Rotate labels so long orbit names don't overlap
ax3.set_xticklabels(ax3.get_xticklabels(), rotation=45, ha="right")
save_chart(fig3, "eda_success_rate_by_orbit.png")

# --- Chart 4: Flight Number vs Orbit ---
print("4. Flight Number vs Orbit...")
g4 = sns.catplot(
    y="Orbit", x="FlightNumber", hue="Class",
    data=df, aspect=3,
)
g4.set(title="Flight Number vs Orbit")
save_chart(g4, "eda_flight_vs_orbit.png")

# --- Chart 5: Payload Mass vs Orbit ---
print("5. Payload Mass vs Orbit...")
g5 = sns.catplot(
    y="Orbit", x="PayloadMass", hue="Class",
    data=df, aspect=3,
)
g5.set(title="Payload Mass vs Orbit")
save_chart(g5, "eda_payload_vs_orbit.png")

# --- Chart 6: Yearly Success Trend ---
print("6. Yearly Success Trend...")
# pd.to_datetime handles mixed date formats; .dt.year extracts integer year
df["Date"] = pd.to_datetime(df["Date"])
yearly_success = df.groupby(df["Date"].dt.year)["Class"].mean()
fig6, ax6 = plt.subplots(figsize=(12, 6))
ax6.plot(yearly_success.index, yearly_success.values, marker="o", linewidth=2, color="#1f77b4")
ax6.set_title("Yearly Average Launch Success Rate")
ax6.set_xlabel("Year")
ax6.set_ylabel("Average Success Rate")
# Integer ticks look cleaner for years than float ticks
ax6.set_xticks(yearly_success.index)
ax6.grid(True, alpha=0.3)
save_chart(fig6, "eda_yearly_success_trend.png")

print("\nAll 6 EDA charts generated.\n")


# ═══════════════════════════════════════════════════════════════════════════
# SECTION B: SQL Analysis
# ═══════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("SECTION B: Running SQL Queries")
print("=" * 60)

df_sql = pd.read_csv(SQL_CSV_URL)
print(f"Loaded SQL dataset: {df_sql.shape[0]} rows, {df_sql.shape[1]} columns")

# Filter out rows with null Date — requirement says to exclude them
df_sql = df_sql[df_sql["Date"].notna()]
print(f"After filtering null dates: {df_sql.shape[0]} rows\n")

# In-memory SQLite — avoids leaving .db files on disk
conn = sqlite3.connect(":memory:")
# if_exists='replace' makes re-runs idempotent
df_sql.to_sql("SPACEXTABLE", conn, if_exists="replace", index=False)

# ---------------------------------------------------------------------------
# Define the 10 queries with descriptive headers
# ---------------------------------------------------------------------------
queries = [
    (
        "1. Unique Launch Sites",
        "SELECT DISTINCT Launch_Site FROM SPACEXTABLE"
    ),
    (
        "2. First 5 records where launch site begins with 'CCA'",
        "SELECT * FROM SPACEXTABLE WHERE Launch_Site LIKE 'CCA%' LIMIT 5"
    ),
    (
        "3. Total payload mass carried by NASA (CRS)",
        "SELECT SUM(PAYLOAD_MASS__KG_) AS Total_Payload_Mass "
        "FROM SPACEXTABLE WHERE Customer = 'NASA (CRS)'"
    ),
    (
        "4. Average payload mass carried by F9 v1.1 booster",
        "SELECT AVG(PAYLOAD_MASS__KG_) AS Avg_Payload_Mass "
        "FROM SPACEXTABLE WHERE Booster_Version LIKE 'F9 v1.1%'"
    ),
    (
        "5. Date of first successful landing on ground pad",
        "SELECT MIN(Date) AS First_Ground_Pad_Success "
        "FROM SPACEXTABLE WHERE Landing_Outcome = 'Success (ground pad)'"
    ),
    (
        "6. Boosters with success on drone ship (payload 4000-6000 kg)",
        "SELECT Booster_Version FROM SPACEXTABLE "
        "WHERE Landing_Outcome = 'Success (drone ship)' "
        "AND PAYLOAD_MASS__KG_ BETWEEN 4000 AND 6000"
    ),
    (
        "7. Total successful and failure mission outcomes",
        "SELECT Mission_Outcome, COUNT(*) AS Count "
        "FROM SPACEXTABLE GROUP BY Mission_Outcome"
    ),
    (
        "8. Booster versions that carried max payload mass",
        "SELECT Booster_Version, PAYLOAD_MASS__KG_ "
        "FROM SPACEXTABLE "
        "WHERE PAYLOAD_MASS__KG_ = (SELECT MAX(PAYLOAD_MASS__KG_) FROM SPACEXTABLE)"
    ),
    (
        "9. Failed drone ship landings in 2015 (month-level detail)",
        # Using LIKE '2015%' to match date strings starting with 2015
        "SELECT Landing_Outcome, Date, Booster_Version "
        "FROM SPACEXTABLE "
        "WHERE Date LIKE '2015%' AND Landing_Outcome = 'Failure (drone ship)'"
    ),
    (
        "10. Landing outcome ranking (2010-06-04 to 2017-03-20)",
        "SELECT Landing_Outcome, COUNT(*) AS cnt "
        "FROM SPACEXTABLE "
        "WHERE Date BETWEEN '2010-06-04' AND '2017-03-20' "
        "GROUP BY Landing_Outcome ORDER BY cnt DESC"
    ),
]

# ---------------------------------------------------------------------------
# Execute queries and write formatted results
# ---------------------------------------------------------------------------
results_path = os.path.join(CHART_DIR, "sql_results.txt")

with open(results_path, "w", encoding="utf-8") as f:
    f.write("SpaceX SQL Analysis Results\n")
    f.write("=" * 70 + "\n\n")

    for header, sql in queries:
        print(f"  Running: {header}")
        result_df = pd.read_sql_query(sql, conn)

        f.write(f"--- {header} ---\n")
        f.write(f"SQL: {sql}\n\n")
        # to_string() keeps alignment clean in fixed-width text files
        f.write(result_df.to_string(index=False))
        f.write("\n\n" + "-" * 70 + "\n\n")

conn.close()
print(f"\n  [OK] SQL results saved: {results_path}")


# ═══════════════════════════════════════════════════════════════════════════
# Summary
# ═══════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("ALL DONE — Generated files:")
print("=" * 60)
# Walk the charts directory and list every file we produced
for fname in sorted(os.listdir(CHART_DIR)):
    fpath = os.path.join(CHART_DIR, fname)
    size_kb = os.path.getsize(fpath) / 1024
    print(f"  {fname:45s} ({size_kb:6.1f} KB)")

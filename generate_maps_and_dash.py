"""
generate_maps_and_dash.py
=========================
Generates static matplotlib map images (simulating Folium maps),
interactive Folium HTML maps, and Plotly Dash chart PNGs for the
SpaceX landing prediction capstone project.

Outputs saved to: C:/Github/spacex-landing-prediction/charts/
"""

import os
import math
import warnings
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import plotly.express as px
import plotly.io as pio
import folium
from folium.plugins import MarkerCluster, MousePosition

# Suppress noisy warnings from kaleido/plotly during image export
warnings.filterwarnings("ignore")

# -- Configuration ----------------------------------------------------------
OUTPUT_DIR = r"C:\Github\spacex-landing-prediction\charts"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Data URLs -- IBM Skills Network S3 bucket (stable, public)
GEO_CSV_URL = (
    "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/"
    "IBM-DS0321EN-SkillsNetwork/datasets/spacex_launch_geo.csv"
)
PART2_CSV_URL = (
    "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/"
    "IBM-DS0321EN-SkillsNetwork/datasets/dataset_part_2.csv"
)

# Consistent dark-background style per project convention
DARK_BG = "#1a1a2e"
WHITE = "#ffffff"
DPI = 150  # high-res output

# -- Helpers ----------------------------------------------------------------

def haversine_km(lat1, lon1, lat2, lon2):
    """
    Haversine formula -- returns great-circle distance in km.
    Chosen over Vincenty because accuracy within ~0.3% is acceptable for
    proximity labels and it avoids extra dependencies (geopy).
    """
    R = 6371.0  # Earth radius in km
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def style_ax_dark(ax, title):
    """Apply the project's dark-background styling to a matplotlib Axes."""
    ax.set_facecolor(DARK_BG)
    ax.figure.set_facecolor(DARK_BG)
    ax.set_title(title, color=WHITE, fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Longitude", color=WHITE, fontsize=11)
    ax.set_ylabel("Latitude", color=WHITE, fontsize=11)
    ax.tick_params(colors=WHITE, labelsize=9)
    for spine in ax.spines.values():
        spine.set_color("#444466")


# ==========================================================================
# LOAD DATA
# ==========================================================================
print("[1/7] Loading geo CSV ...")
geo_df = pd.read_csv(GEO_CSV_URL)
geo_df = geo_df[["Launch Site", "Lat", "Long", "class"]]

print("[2/7] Loading dataset_part_2 CSV ...")
part2_df = pd.read_csv(PART2_CSV_URL)

# Detect the booster version column name -- dataset may use either spelling
booster_col = None
for candidate in ["Booster Version", "BoosterVersion", "Booster_Version"]:
    if candidate in part2_df.columns:
        booster_col = candidate
        break
if booster_col is None:
    for c in part2_df.columns:
        if "booster" in c.lower():
            booster_col = c
            break
print("    -> Booster column detected: %s" % booster_col)

# ==========================================================================
# SECTION A -- STATIC MATPLOTLIB MAPS
# ==========================================================================

# Unique sites for labelling
sites = geo_df.groupby("Launch Site").first().reset_index()

# ---------- A1: Launch Sites Map ----------------------------------------
print("[3/7] Generating map_launch_sites.png ...")
fig, ax = plt.subplots(figsize=(10, 7))
style_ax_dark(ax, "SpaceX Launch Sites")
ax.set_facecolor("#162447")

for _, row in sites.iterrows():
    ax.scatter(row["Long"], row["Lat"], s=120, c="#e94560", edgecolors=WHITE,
               linewidths=1.2, zorder=5)
    ax.annotate(
        row["Launch Site"],
        (row["Long"], row["Lat"]),
        textcoords="offset points", xytext=(8, 8),
        fontsize=9, color="#f0f0f0", fontweight="bold",
        arrowprops=dict(arrowstyle="->", color="#888888", lw=0.8),
    )

ax.margins(0.15)
ax.grid(True, color="#333355", linewidth=0.5, alpha=0.6)
fig.savefig(os.path.join(OUTPUT_DIR, "map_launch_sites.png"),
            dpi=DPI, bbox_inches="tight", facecolor=fig.get_facecolor())
plt.close(fig)

# ---------- A2: Launch Outcomes Map -------------------------------------
print("[4/7] Generating map_launch_outcomes.png ...")
fig, ax = plt.subplots(figsize=(10, 7))
style_ax_dark(ax, "Launch Success/Failure by Site")
ax.set_facecolor("#162447")

# Slight jitter so overlapping dots at the same site become visible
np.random.seed(42)
jitter_lat = np.random.normal(0, 0.012, len(geo_df))
jitter_lon = np.random.normal(0, 0.012, len(geo_df))

colors = geo_df["class"].map({1: "#00ff7f", 0: "#ff4444"})
ax.scatter(
    geo_df["Long"] + jitter_lon,
    geo_df["Lat"] + jitter_lat,
    c=colors, s=50, alpha=0.85, edgecolors="#222222", linewidths=0.4, zorder=5,
)

success_patch = mpatches.Patch(color="#00ff7f", label="Success (class=1)")
failure_patch = mpatches.Patch(color="#ff4444", label="Failure (class=0)")
ax.legend(handles=[success_patch, failure_patch], loc="lower left",
          fontsize=9, facecolor="#1a1a2e", edgecolor="#555577",
          labelcolor=WHITE)

ax.margins(0.15)
ax.grid(True, color="#333355", linewidth=0.5, alpha=0.6)
fig.savefig(os.path.join(OUTPUT_DIR, "map_launch_outcomes.png"),
            dpi=DPI, bbox_inches="tight", facecolor=fig.get_facecolor())
plt.close(fig)

# ---------- A3: Proximity Analysis Map ----------------------------------
print("[5/7] Generating map_proximity.png ...")

KSC_LAT, KSC_LON = 28.573255, -80.646895

proximity_points = {
    "Coastline":         (28.56, -80.57),
    "Highway (US-1)":    (28.56, -80.60),
    "Railway":           (28.57, -80.58),
    "Titusville (city)": (28.61, -80.81),
}

fig, ax = plt.subplots(figsize=(10, 8))
style_ax_dark(ax, "KSC LC-39A Proximity Analysis")
ax.set_facecolor("#162447")

ax.scatter(KSC_LON, KSC_LAT, s=180, c="#e94560", edgecolors=WHITE,
           linewidths=1.5, zorder=10, label="KSC LC-39A")

line_colors = ["#00b4d8", "#ffbe0b", "#8338ec", "#06d6a0"]
for idx, (name, (plat, plon)) in enumerate(proximity_points.items()):
    dist = haversine_km(KSC_LAT, KSC_LON, plat, plon)
    color = line_colors[idx % len(line_colors)]
    ax.plot([KSC_LON, plon], [KSC_LAT, plat], color=color, linewidth=2,
            linestyle="--", zorder=6)
    ax.scatter(plon, plat, s=90, c=color, edgecolors=WHITE, linewidths=1, zorder=8)
    mid_lon = (KSC_LON + plon) / 2
    mid_lat = (KSC_LAT + plat) / 2
    ax.annotate(
        "%s\n~%.1f km" % (name, dist),
        (mid_lon, mid_lat),
        fontsize=8, color=color, fontweight="bold",
        ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.3", fc=DARK_BG, ec=color, alpha=0.85),
    )

ax.legend(loc="upper left", fontsize=9, facecolor=DARK_BG,
          edgecolor="#555577", labelcolor=WHITE)
ax.margins(0.25)
ax.grid(True, color="#333355", linewidth=0.5, alpha=0.6)
fig.savefig(os.path.join(OUTPUT_DIR, "map_proximity.png"),
            dpi=DPI, bbox_inches="tight", facecolor=fig.get_facecolor())
plt.close(fig)

# ==========================================================================
# SECTION A -- FOLIUM HTML MAPS
# ==========================================================================
print("[5b/7] Generating Folium HTML maps ...")

center_lat = sites["Lat"].mean()
center_lon = sites["Long"].mean()
m_sites = folium.Map(location=[center_lat, center_lon], zoom_start=5,
                     tiles="OpenStreetMap")
MousePosition().add_to(m_sites)

for _, row in sites.iterrows():
    folium.CircleMarker(
        location=[row["Lat"], row["Long"]],
        radius=10, color="#e94560", fill=True, fill_color="#e94560",
        fill_opacity=0.8, popup=row["Launch Site"],
    ).add_to(m_sites)
    folium.Marker(
        location=[row["Lat"], row["Long"]],
        icon=folium.DivIcon(
            html='<div style="font-size:10px;font-weight:bold;color:#333;">%s</div>' % row["Launch Site"]
        ),
    ).add_to(m_sites)

m_sites.save(os.path.join(OUTPUT_DIR, "map_sites.html"))

m_outcomes = folium.Map(location=[center_lat, center_lon], zoom_start=5,
                        tiles="OpenStreetMap")
MousePosition().add_to(m_outcomes)
marker_cluster = MarkerCluster().add_to(m_outcomes)

for _, row in geo_df.iterrows():
    icon_color = "green" if row["class"] == 1 else "red"
    folium.Marker(
        location=[row["Lat"], row["Long"]],
        icon=folium.Icon(color=icon_color),
        popup="%s -- %s" % (row["Launch Site"], "Success" if row["class"] == 1 else "Failure"),
    ).add_to(marker_cluster)

m_outcomes.save(os.path.join(OUTPUT_DIR, "map_outcomes.html"))

# ==========================================================================
# SECTION B -- PLOTLY DASH CHARTS (static PNGs)
# ==========================================================================
print("[6/7] Generating dash_pie_all_sites.png ...")

# Detect column names dynamically -- IBM datasets vary between cohorts
class_col = next((c for c in ["Class", "class"] if c in part2_df.columns), None)
site_col = next((c for c in ["LaunchSite", "Launch Site"] if c in part2_df.columns), None)
payload_col = next((c for c in ["PayloadMass", "Payload Mass (kg)"] if c in part2_df.columns), None)

print("    -> Class: %s, Site: %s, Payload: %s, Booster: %s" % (class_col, site_col, payload_col, booster_col))

success_by_site = part2_df[part2_df[class_col] == 1].groupby(site_col).size().reset_index(name="SuccessCount")

fig_pie_all = px.pie(
    success_by_site,
    values="SuccessCount",
    names=site_col,
    title="Total Success Launches by Site",
    color_discrete_sequence=px.colors.qualitative.Set2,
)
fig_pie_all.update_layout(
    paper_bgcolor=DARK_BG, plot_bgcolor=DARK_BG,
    font=dict(color=WHITE, size=13),
    title_font_size=16,
)
pio.write_image(fig_pie_all, os.path.join(OUTPUT_DIR, "dash_pie_all_sites.png"),
                width=900, height=600, scale=2)

# ---------- B2: Pie chart -- KSC LC-39A success vs failure ---------------
print("[6b/7] Generating dash_pie_ksc.png ...")

ksc_df = part2_df[part2_df[site_col] == "KSC LC-39A"]
ksc_counts = ksc_df[class_col].value_counts().reset_index()
ksc_counts.columns = ["Outcome", "Count"]
ksc_counts["Outcome"] = ksc_counts["Outcome"].map({1: "Success", 0: "Failed"})

fig_pie_ksc = px.pie(
    ksc_counts,
    values="Count",
    names="Outcome",
    title="KSC LC-39A: Success vs Failed",
    color="Outcome",
    color_discrete_map={"Success": "#00ff7f", "Failed": "#ff4444"},
)
fig_pie_ksc.update_layout(
    paper_bgcolor=DARK_BG, plot_bgcolor=DARK_BG,
    font=dict(color=WHITE, size=13),
    title_font_size=16,
)
pio.write_image(fig_pie_ksc, os.path.join(OUTPUT_DIR, "dash_pie_ksc.png"),
                width=900, height=600, scale=2)

# ---------- B3: Scatter -- Payload vs Success coloured by Booster --------
print("[7/7] Generating dash_scatter_payload.png ...")

fig_scatter = px.scatter(
    part2_df,
    x=payload_col,
    y=class_col,
    color=booster_col,
    title="Correlation between Payload and Success for All Sites",
    labels={payload_col: "Payload Mass (kg)", class_col: "Class (0=Fail, 1=Success)"},
    opacity=0.75,
    color_discrete_sequence=px.colors.qualitative.Vivid,
)
fig_scatter.update_layout(
    paper_bgcolor=DARK_BG, plot_bgcolor=DARK_BG,
    font=dict(color=WHITE, size=12),
    title_font_size=15,
    xaxis=dict(gridcolor="#333355"),
    yaxis=dict(gridcolor="#333355", dtick=1),
    legend_title_text="Booster Version",
)
pio.write_image(fig_scatter, os.path.join(OUTPUT_DIR, "dash_scatter_payload.png"),
                width=1100, height=600, scale=2)

# ==========================================================================
# SUMMARY
# ==========================================================================
expected_files = [
    "map_launch_sites.png", "map_launch_outcomes.png", "map_proximity.png",
    "map_sites.html", "map_outcomes.html",
    "dash_pie_all_sites.png", "dash_pie_ksc.png", "dash_scatter_payload.png",
]

print("")
print("[OK] Output verification:")
all_ok = True
for f in expected_files:
    path = os.path.join(OUTPUT_DIR, f)
    exists = os.path.isfile(path)
    size = os.path.getsize(path) if exists else 0
    if exists:
        print("  [Y] %-35s (%8d bytes)" % (f, size))
    else:
        print("  [X] %-35s MISSING" % f)
        all_ok = False

if all_ok:
    print("\n[DONE] All 8 files generated successfully!")
else:
    print("\n[WARN] Some files are missing -- check errors above.")

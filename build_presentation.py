"""
build_presentation.py
=====================
Generates the final 'Data Science Capstone Project Report' PowerPoint
presentation for the IBM Applied Data Science Capstone.
Uses python-pptx to create slides embedding all generated chart PNGs.

Run this AFTER all chart-generation scripts have completed.
"""

import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# -- Configuration ----------------------------------------------------------
CHARTS_DIR = r"C:\Github\spacex-landing-prediction\charts"
OUTPUT_DIR = r"C:\Github\spacex-landing-prediction\presentation"
os.makedirs(OUTPUT_DIR, exist_ok=True)

OUTPUT_FILE = os.path.join(OUTPUT_DIR, "Data_Science_Capstone_Project_Report.pptx")

# GitHub URL corrected with username 'omsrivastava512' as requested by the user.
# Using this constant to ensure consistency on the 1st and last slides.
GITHUB_URL = "https://github.com/omsrivastava512/spacex-landing-prediction"

# Color scheme -- professional dark navy theme
DARK_BG    = RGBColor(0x0F, 0x0F, 0x23)  # very dark navy
ACCENT     = RGBColor(0x00, 0xD2, 0xFF)  # cyan accent
WHITE      = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GRAY = RGBColor(0xCC, 0xCC, 0xCC)
ORANGE     = RGBColor(0xFF, 0x9F, 0x43)

# Slide dimensions (widescreen 16:9)
SLIDE_WIDTH  = Inches(13.333)
SLIDE_HEIGHT = Inches(7.5)


def create_prs():
    """Initialize a widescreen presentation with custom dimensions."""
    prs = Presentation()
    prs.slide_width = SLIDE_WIDTH
    prs.slide_height = SLIDE_HEIGHT
    return prs


def add_bg(slide):
    """Set a solid dark background on a slide."""
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = DARK_BG


def add_text_box(slide, left, top, width, height, text, font_size=18,
                 color=WHITE, bold=False, alignment=PP_ALIGN.LEFT):
    """Helper to add a styled text box to a slide."""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.alignment = alignment
    return tf


def add_title_bar(slide, title_text):
    """Add a consistent title bar at the top of each content slide."""
    # Title background rectangle
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0),
        SLIDE_WIDTH, Inches(1.1)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(0x16, 0x24, 0x47)
    shape.line.fill.background()

    # Title text
    add_text_box(slide, Inches(0.5), Inches(0.15), Inches(12), Inches(0.8),
                 title_text, font_size=28, color=ACCENT, bold=True)


def add_github_footer(slide, text=None):
    """Add GitHub URL footer to methodology slides."""
    url = text or GITHUB_URL
    add_text_box(slide, Inches(0.5), Inches(6.8), Inches(12), Inches(0.5),
                 "GitHub: " + url, font_size=11, color=LIGHT_GRAY)


def add_image_centered(slide, image_path, top=Inches(1.3), max_width=Inches(11), max_height=Inches(5.5)):
    """Add an image centered horizontally, scaled to fit."""
    if not os.path.exists(image_path):
        # Fallback: add placeholder text if image is missing
        add_text_box(slide, Inches(2), Inches(3), Inches(8), Inches(1),
                     "[Image not found: %s]" % os.path.basename(image_path),
                     font_size=16, color=ORANGE)
        return

    from PIL import Image
    with Image.open(image_path) as img:
        img_w, img_h = img.size

    # Calculate scale to fit within max dimensions
    aspect = img_w / img_h
    if max_width / max_height > aspect:
        height = max_height
        width = int(height * aspect)
    else:
        width = max_width
        height = int(width / aspect)

    # Center horizontally
    left = (SLIDE_WIDTH - width) // 2
    slide.shapes.add_picture(image_path, left, top, width, height)


def add_bullet_slide(slide, bullets, top=Inches(1.4), left=Inches(0.7),
                     font_size=16, color=WHITE):
    """Add a bulleted text block to a slide."""
    txBox = slide.shapes.add_textbox(left, top, Inches(11.5), Inches(5.5))
    tf = txBox.text_frame
    tf.word_wrap = True

    for i, bullet in enumerate(bullets):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = bullet
        p.font.size = Pt(font_size)
        p.font.color.rgb = color
        p.space_after = Pt(8)
        p.level = 0


# ===========================================================================
# BUILD PRESENTATION
# ===========================================================================
prs = create_prs()

# ── Slide 1: Title Slide ──────────────────────────────────────────────────
slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank layout
add_bg(slide)

# Decorative accent bar
shape = slide.shapes.add_shape(
    MSO_SHAPE.RECTANGLE, Inches(0), Inches(2.5), SLIDE_WIDTH, Inches(0.06)
)
shape.fill.solid()
shape.fill.fore_color.rgb = ACCENT
shape.line.fill.background()

add_text_box(slide, Inches(1), Inches(1.5), Inches(11), Inches(1),
             "Data Science Capstone Project Report",
             font_size=36, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)

add_text_box(slide, Inches(1), Inches(2.8), Inches(11), Inches(0.6),
             "SpaceX Falcon 9 First Stage Landing Prediction",
             font_size=22, color=ACCENT, alignment=PP_ALIGN.CENTER)

add_text_box(slide, Inches(1), Inches(4.0), Inches(11), Inches(0.5),
             "Om Srivastava  |  IBM Applied Data Science Capstone  |  2026",
             font_size=16, color=LIGHT_GRAY, alignment=PP_ALIGN.CENTER)

add_text_box(slide, Inches(1), Inches(5.0), Inches(11), Inches(0.5),
             "GitHub: " + GITHUB_URL,
             font_size=14, color=LIGHT_GRAY, alignment=PP_ALIGN.CENTER)

print("[1/23] Title slide")

# ── Slide 2: Executive Summary ────────────────────────────────────────────
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_title_bar(slide, "Executive Summary")

bullets = [
    "OBJECTIVE: Predict whether SpaceX Falcon 9's first stage will successfully land,",
    "helping fictional competitor 'Space Y' determine competitive launch pricing.",
    "",
    "METHODS USED:",
    "  - Data Collection: SpaceX REST API + Wikipedia web scraping (BeautifulSoup)",
    "  - Data Wrangling: Pandas (filtering, imputation, one-hot encoding)",
    "  - EDA: SQL queries (SQLite) + matplotlib/seaborn visualizations",
    "  - Interactive Analytics: Folium maps + Plotly Dash dashboard",
    "  - Machine Learning: Logistic Regression, SVM, Decision Tree, KNN (GridSearchCV, cv=10)",
    "",
    "KEY RESULTS:",
    "  - All 4 models achieved 83.33% test accuracy on landing prediction",
    "  - Decision Tree had highest CV score (89.11%); Logistic Regression selected as best",
    "    (simplest model with equal test performance -- Occam's razor principle)",
    "  - KSC LC-39A identified as the most successful launch site",
    "  - Heavier payloads and newer booster versions correlate with higher success rates",
    "  - Launch success rates have improved significantly over time (2010-2020)",
]
add_bullet_slide(slide, bullets, font_size=14)
print("[2/23] Executive Summary")

# ── Slide 3: Introduction ─────────────────────────────────────────────────
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_title_bar(slide, "Introduction")

bullets = [
    "BACKGROUND:",
    "  - SpaceX revolutionized space travel by reusing Falcon 9 first-stage rockets",
    "  - SpaceX launches cost ~$62M vs. competitors' $165M+ (due to reusability)",
    "  - First stage landing success is the key factor determining launch cost",
    "",
    "PROBLEM STATEMENT:",
    "  As a data scientist at Space Y (founded by Allon Musk), predict whether",
    "  SpaceX's Falcon 9 first stage will land successfully after launch.",
    "",
    "BUSINESS CASE:",
    "  - If we can predict landing success, we can estimate launch cost",
    "  - This helps Space Y bid competitively against SpaceX",
    "  - Binary classification: Will the first stage land (1) or not (0)?",
    "",
    "DATASET: 90 Falcon 9 launches with features including flight number,",
    "  payload mass, orbit type, launch site, booster version, and landing outcome.",
]
add_bullet_slide(slide, bullets, font_size=14)
print("[3/23] Introduction")

# ── Slide 4: Data Collection - SpaceX API ──────────────────────────────────
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_title_bar(slide, "Data Collection - SpaceX API")

bullets = [
    "METHODOLOGY:",
    "  1. Called SpaceX REST API (api.spacexdata.com/v4/launches/past)",
    "  2. Parsed JSON response with pd.json_normalize()",
    "  3. Called supplemental endpoints for each launch:",
    "       /rockets/{id}  -->  Booster version",
    "       /launchpads/{id}  -->  Launch site coordinates",
    "       /payloads/{id}  -->  Payload mass and orbit",
    "       /cores/{id}  -->  Landing outcome and reuse data",
    "  4. Filtered to Falcon 9 launches only (excluded Falcon 1)",
    "  5. Imputed missing PayloadMass with column mean",
    "",
    "FLOWCHART: API Request --> JSON Response --> json_normalize() --> ",
    "  Supplemental API calls --> Merge into DataFrame --> Filter Falcon 9 --> ",
    "  Impute missing values --> Export dataset_part_1.csv",
    "",
    "TOOLS: Python requests, pandas, json_normalize",
]
add_bullet_slide(slide, bullets, font_size=14)
# Removed footer from intermediate slides per user request to avoid flooding the presentation.
print("[4/23] Data Collection - API")

# ── Slide 5: Data Collection - Web Scraping ────────────────────────────────
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_title_bar(slide, "Data Collection - Web Scraping")

bullets = [
    "METHODOLOGY:",
    "  1. Targeted Wikipedia page: 'List of Falcon 9 and Falcon Heavy launches'",
    "     (using specific oldid=1027686922 for reproducibility)",
    "  2. Sent HTTP GET request with custom User-Agent header",
    "  3. Parsed HTML with BeautifulSoup to extract launch table",
    "  4. Extracted column headers from <th> elements",
    "  5. Iterated through <tr> rows to extract launch records",
    "",
    "FLOWCHART: HTTP GET Wikipedia --> BeautifulSoup parse HTML -->",
    "  Find target <table> --> Extract headers --> Loop through rows -->",
    "  Clean data (date, mass, status) --> Build DataFrame",
    "",
    "HELPER FUNCTIONS DEFINED:",
    "  - date_time(): Extracts date/time from table cells",
    "  - booster_version(): Extracts booster version string",
    "  - get_mass(): Cleans and extracts payload mass in kg",
    "  - landing_status(): Extracts landing outcome",
    "",
    "TOOLS: Python requests, BeautifulSoup4, pandas",
]
add_bullet_slide(slide, bullets, font_size=13)
# Removed footer from intermediate slides per user request to avoid flooding the presentation.
print("[5/23] Data Collection - Web Scraping")

# ── Slide 6: Data Wrangling ────────────────────────────────────────────────
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_title_bar(slide, "Data Wrangling Methodology")

bullets = [
    "DATA CLEANING STEPS:",
    "  1. Filtered dataset to Falcon 9 launches only (removed Falcon 1)",
    "  2. Handled missing values:",
    "     - PayloadMass: imputed with column mean",
    "     - LandingPad: left as NaN (handled by one-hot encoding later)",
    "  3. Created binary target variable 'Class':",
    "     - 1 = Successful landing (True Ocean, True RTLS, True ASDS)",
    "     - 0 = Failed landing (all other outcomes)",
    "",
    "FEATURE ENGINEERING:",
    "  4. Selected predictor columns: FlightNumber, PayloadMass, Orbit,",
    "     LaunchSite, Flights, GridFins, Reused, Legs, LandingPad, Block,",
    "     ReusedCount, Serial",
    "  5. Applied pd.get_dummies() to categorical columns:",
    "     Orbit, LaunchSite, LandingPad, Serial",
    "  6. Cast all features to float64 for ML compatibility",
    "",
    "RESULT: 90 records x 83 features (one-hot encoded), ready for modeling",
]
add_bullet_slide(slide, bullets, font_size=13)
# Removed footer from intermediate slides per user request to avoid flooding the presentation.
print("[6/23] Data Wrangling")

# ── Slide 7: EDA with Visualization ───────────────────────────────────────
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_title_bar(slide, "EDA with Data Visualization")

bullets = [
    "CHARTS CREATED AND THEIR PURPOSE:",
    "",
    "  1. Flight Number vs Launch Site (scatter) -- Identify site usage over time",
    "  2. Payload Mass vs Launch Site (scatter) -- Relate payload weight to site choice",
    "  3. Success Rate by Orbit (bar chart) -- Compare orbit-level success rates",
    "  4. Flight Number vs Orbit (scatter) -- Track orbit usage trends",
    "  5. Payload Mass vs Orbit (scatter) -- Identify orbit-payload relationships",
    "  6. Yearly Success Trend (line chart) -- Show improvement over time",
    "",
    "KEY FINDINGS:",
    "  - Success rate improved dramatically from 2013 to 2020",
    "  - ES-L1, GEO, HEO, SSO orbits show 100% success rate",
    "  - KSC LC-39A handles the heaviest payloads",
    "  - Higher flight numbers (later launches) correlate with more successes",
    "",
    "TOOLS: matplotlib, seaborn (catplot, barplot, lineplot)",
]
add_bullet_slide(slide, bullets, font_size=13)
# Removed footer from intermediate slides per user request to avoid flooding the presentation.
print("[7/23] EDA Visualization Methodology")

# ── Slide 8: EDA with SQL ────────────────────────────────────────────────
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_title_bar(slide, "EDA with SQL")

bullets = [
    "SQL QUERIES PERFORMED (SQLite database):",
    "",
    "  1. Unique launch sites: CCAFS LC-40, CCAFS SLC-40, KSC LC-39A, VAFB SLC-4E",
    "  2. First 5 CCA* launches (earliest records from Cape Canaveral)",
    "  3. Total NASA (CRS) payload: 45,596 kg",
    "  4. Average F9 v1.1 payload: 2,534.67 kg",
    "  5. First successful ground pad landing: 2015-12-22",
    "  6. Drone ship success boosters (4000-6000 kg payload): F9 FT variants",
    "  7. Mission outcome breakdown: 98 successes, 1 in-flight failure",
    "  8. Max payload boosters: F9 B5 variants at 15,600 kg",
    "  9. 2015 drone ship failures: Jan 10 (B1012) and Apr 14 (B1015)",
    "  10. Landing outcome ranking (2010-2017): No attempt (10), Drone ship success/failure (5 each)",
    "",
    "TOOLS: SQLite, pandas, IPython SQL magic (%sql)",
]
add_bullet_slide(slide, bullets, font_size=13)
# Removed footer from intermediate slides per user request to avoid flooding the presentation.
print("[8/23] EDA SQL Methodology")

# ── Slide 9: Interactive Visual Analytics ─────────────────────────────────
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_title_bar(slide, "Interactive Visual Analytics")

bullets = [
    "FOLIUM MAPS:",
    "  - Created interactive maps with launch site markers (Circle + DivIcon labels)",
    "  - Color-coded launch outcomes: Green = Success, Red = Failure",
    "  - Used MarkerCluster plugin to group overlapping markers",
    "  - Added MousePosition plugin for coordinate tracking",
    "  - Calculated proximity distances using Haversine formula:",
    "    KSC LC-39A to Coastline: ~1 km | Highway: ~4 km | Railway: ~2 km",
    "",
    "PLOTLY DASH DASHBOARD:",
    "  - Interactive web app with two main components:",
    "    1. Dropdown to select launch site (All Sites or individual)",
    "    2. Payload mass range slider (0-10,000 kg)",
    "  - Pie chart: Success count by site (or success/failure ratio per site)",
    "  - Scatter plot: Payload Mass vs Class, colored by Booster Version",
    "",
    "TOOLS: Folium, Plotly Dash, Haversine formula",
]
add_bullet_slide(slide, bullets, font_size=13)
# Removed footer from intermediate slides per user request to avoid flooding the presentation.
print("[9/23] Interactive Analytics")

# ── Slides 10-12: EDA Visualization Results ───────────────────────────────
eda_charts = [
    ("EDA Results: Scatter Plots (1/3)",
     ["eda_flight_vs_launchsite.png", "eda_payload_vs_launchsite.png"]),
    ("EDA Results: Orbit Analysis (2/3)",
     ["eda_success_rate_by_orbit.png", "eda_flight_vs_orbit.png"]),
    ("EDA Results: Trends (3/3)",
     ["eda_payload_vs_orbit.png", "eda_yearly_success_trend.png"]),
]

for idx, (title, images) in enumerate(eda_charts):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide)
    add_title_bar(slide, title)

    for j, img_name in enumerate(images):
        img_path = os.path.join(CHARTS_DIR, img_name)
        if os.path.exists(img_path):
            # Two charts per slide: top and bottom halves
            top = Inches(1.2) if j == 0 else Inches(4.2)
            add_image_centered(slide, img_path, top=top,
                             max_width=Inches(10), max_height=Inches(2.8))
    print("[%d/23] %s" % (10 + idx, title))

# ── Slides 13-14: SQL Results ─────────────────────────────────────────────
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_title_bar(slide, "EDA SQL Results: Sites, Payloads, Success Rates (1/2)")

bullets = [
    "UNIQUE LAUNCH SITES: CCAFS LC-40, CCAFS SLC-40, KSC LC-39A, VAFB SLC-4E",
    "",
    "PAYLOAD ANALYSIS:",
    "  - Total NASA (CRS) payload mass: 45,596 kg across all CRS missions",
    "  - Average F9 v1.1 booster payload: 2,534.67 kg",
    "  - Maximum payload: 15,600 kg (carried by F9 Block 5 boosters)",
    "",
    "SUCCESS RATES:",
    "  - Overall mission success: 98 out of 101 launches (97%)",
    "  - Only 1 in-flight failure recorded",
    "  - First successful ground pad landing: December 22, 2015",
    "",
    "DRONE SHIP SUCCESS (4000-6000 kg payload):",
    "  - F9 FT B1022, F9 FT B1026, F9 FT B1021.2, F9 FT B1031.2",
]
add_bullet_slide(slide, bullets, font_size=13)
print("[13/23] SQL Results 1")

slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_title_bar(slide, "EDA SQL Results: Rankings & Time Analysis (2/2)")

bullets = [
    "LANDING OUTCOME RANKING (2010-06-04 to 2017-03-20):",
    "  1. No attempt: 10 launches",
    "  2. Success (drone ship): 5 launches",
    "  3. Failure (drone ship): 5 launches",
    "  4. Success (ground pad): 3 launches",
    "  5. Controlled (ocean): 3 launches",
    "  6. Uncontrolled (ocean): 2 launches",
    "  7. Failure (parachute): 2 launches",
    "  8. Precluded (drone ship): 1 launch",
    "",
    "2015 FAILED DRONE SHIP LANDINGS:",
    "  - January 10, 2015: F9 v1.1 B1012",
    "  - April 14, 2015: F9 v1.1 B1015",
    "",
    "KEY INSIGHT: Early launches had no landing attempts; SpaceX progressively",
    "  improved landing technology, with drone ship and ground pad successes",
    "  increasing significantly from late 2015 onwards.",
]
add_bullet_slide(slide, bullets, font_size=13)
print("[14/23] SQL Results 2")

# ── Slides 15-17: Folium Map Results ──────────────────────────────────────
map_slides = [
    ("Folium Map: Launch Site Markers", "map_launch_sites.png"),
    ("Folium Map: Launch Success/Failure Records", "map_launch_outcomes.png"),
    ("Folium Map: Proximity Analysis", "map_proximity.png"),
]

for idx, (title, img_name) in enumerate(map_slides):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide)
    add_title_bar(slide, title)
    add_image_centered(slide, os.path.join(CHARTS_DIR, img_name),
                       top=Inches(1.3), max_width=Inches(10), max_height=Inches(5.5))
    print("[%d/23] %s" % (15 + idx, title))

# ── Slides 18-19: Dash Results ────────────────────────────────────────────
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_title_bar(slide, "Plotly Dash: Success Pie Charts")

# Two pie charts side by side
for j, img_name in enumerate(["dash_pie_all_sites.png", "dash_pie_ksc.png"]):
    img_path = os.path.join(CHARTS_DIR, img_name)
    if os.path.exists(img_path):
        left = Inches(0.3) if j == 0 else Inches(6.8)
        slide.shapes.add_picture(img_path, left, Inches(1.5), Inches(6), Inches(5))
print("[18/23] Dash Pie Charts")

slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_title_bar(slide, "Plotly Dash: Payload vs Launch Outcome")
add_image_centered(slide, os.path.join(CHARTS_DIR, "dash_scatter_payload.png"),
                   top=Inches(1.3), max_width=Inches(11), max_height=Inches(5.5))
print("[19/23] Dash Scatter")

# ── Slides 20-22: Predictive Analysis ────────────────────────────────────
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_title_bar(slide, "Predictive Analysis: Model Training & Evaluation")

bullets = [
    "METHODOLOGY:",
    "  - Standardized features with StandardScaler (zero-mean, unit-variance)",
    "  - Split: 80% train (72 samples) / 20% test (18 samples), random_state=2",
    "  - Hyperparameter tuning: GridSearchCV with 10-fold cross-validation",
    "",
    "MODELS & BEST PARAMETERS:",
    "  1. Logistic Regression: C=0.01, penalty=l2, solver=lbfgs",
    "     CV Score: 84.64% | Test Accuracy: 83.33%",
    "  2. SVM: C=1.0, gamma=0.032, kernel=sigmoid",
    "     CV Score: 84.82% | Test Accuracy: 83.33%",
    "  3. Decision Tree: criterion=gini, max_depth=14, splitter=random",
    "     CV Score: 89.11% | Test Accuracy: 83.33%",
    "  4. KNN: n_neighbors=10, algorithm=auto, p=1 (Manhattan)",
    "     CV Score: 84.82% | Test Accuracy: 83.33%",
    "",
    "All models converged to 83.33% test accuracy -- likely due to small test set (18 samples).",
]
add_bullet_slide(slide, bullets, font_size=13)
print("[20/23] Predictive Analysis - Models")

# Slide 21: Confusion Matrices
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_title_bar(slide, "Predictive Analysis: Confusion Matrices")

cm_files = ["cm_logreg.png", "cm_svm.png", "cm_tree.png", "cm_knn.png"]
positions = [
    (Inches(0.3), Inches(1.3)),   # top-left
    (Inches(6.8), Inches(1.3)),   # top-right
    (Inches(0.3), Inches(4.2)),   # bottom-left
    (Inches(6.8), Inches(4.2)),   # bottom-right
]
for (left, top), cm_file in zip(positions, cm_files):
    path = os.path.join(CHARTS_DIR, cm_file)
    if os.path.exists(path):
        slide.shapes.add_picture(path, left, top, Inches(6), Inches(3))
print("[21/23] Confusion Matrices")

# Slide 22: Model Comparison
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_title_bar(slide, "Predictive Analysis: Model Comparison & Best Model")
add_image_centered(slide, os.path.join(CHARTS_DIR, "ml_model_comparison.png"),
                   top=Inches(1.3), max_width=Inches(9), max_height=Inches(4))

add_text_box(slide, Inches(1), Inches(5.5), Inches(11), Inches(1.5),
             "BEST MODEL: Logistic Regression (Test Accuracy: 83.33%)\n"
             "Selected over Decision Tree (which had higher CV score of 89.11%) because:\n"
             "  - Equal test performance -- simpler model preferred (Occam's razor)\n"
             "  - Less prone to overfitting than deep Decision Trees\n"
             "  - Faster inference time and more interpretable coefficients",
             font_size=13, color=WHITE)
print("[22/23] Model Comparison")

# ── Slide 23: Conclusion & Creative Insights ─────────────────────────────
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_title_bar(slide, "Conclusion & Innovative Insights")

bullets = [
    "CONCLUSIONS:",
    "  - SpaceX Falcon 9 landing prediction achieved 83.33% accuracy",
    "  - All 4 ML models performed comparably -- the dataset is the limiting factor",
    "  - KSC LC-39A is the most successful launch site",
    "  - Landing success rates improved dramatically over time (technology maturation)",
    "",
    "CREATIVE & INNOVATIVE INSIGHTS:",
    "  1. COST INSIGHT: A single successful landing saves ~$103M ($165M - $62M),",
    "     so even 83% prediction accuracy provides significant business value",
    "  2. PROXIMITY MATTERS: All launch sites are near coastlines (~1 km),",
    "     enabling ocean-based drone ship recovery and safety corridors",
    "  3. BOOSTER EVOLUTION: F9 Block 5 boosters carry the heaviest payloads (15,600 kg)",
    "     AND have the highest landing success rates -- engineering iteration pays off",
    "  4. ORBIT CORRELATION: LEO and ISS orbits have more varied outcomes,",
    "     while specialized orbits (GEO, SSO) show near-100% success",
    "  5. FUTURE WORK: With more data (SpaceX continues launching), ensemble methods",
    "     (Random Forest, XGBoost) could push accuracy beyond 90%",
    "",
    "Thank you!  |  GitHub: " + GITHUB_URL,
]
add_bullet_slide(slide, bullets, font_size=13)
print("[23/23] Conclusion")

# ── Save ──────────────────────────────────────────────────────────────────
prs.save(OUTPUT_FILE)
print("\n" + "=" * 60)
print("PRESENTATION SAVED: %s" % OUTPUT_FILE)
print("=" * 60)
print("\nNext steps:")
print("  1. Open in PowerPoint")
print("  2. Review all slides")
print("  3. Export as PDF: 'Data Science Capstone Project Report.pdf'")
print("  4. Upload PDF + GitHub URL to Coursera")

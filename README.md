# SpaceX Falcon 9 Landing Prediction — IBM Applied Data Science Capstone

## Overview
This project predicts whether the SpaceX Falcon 9 first stage will successfully land after launch. Reusability of the first stage is the primary reason SpaceX can offer launches at $62M compared to $165M+ for competitors. Accurately predicting landing success helps rival companies (like the fictional "Space Y") determine competitive launch pricing.

## Project Structure
```
├── notebooks/
│   ├── 01_data_collection_api.ipynb       # SpaceX REST API data collection
│   ├── 02_data_collection_webscraping.ipynb  # Wikipedia web scraping
│   ├── 03_eda_dataviz.ipynb               # EDA with matplotlib/seaborn
│   ├── 04_eda_sql.ipynb                   # EDA with SQL (SQLite)
│   ├── 05_interactive_visual_analytics.ipynb  # Folium maps
│   ├── 06_machine_learning_prediction.ipynb   # ML classification pipeline
│   └── spacex_dash_app.py                 # Plotly Dash interactive dashboard
├── data/                                  # Generated/downloaded datasets
├── charts/                                # Generated chart images
└── presentation/                          # Final capstone report (PPTX/PDF)
```

## Methodology
1. **Data Collection**: SpaceX REST API (`api.spacexdata.com/v4/`) + Wikipedia web scraping with BeautifulSoup
2. **Data Wrangling**: Filtering Falcon 9 launches, imputing missing `PayloadMass` values, one-hot encoding categoricals
3. **Exploratory Data Analysis**: 
   - Visualization (scatter plots, bar charts, line charts) with seaborn & matplotlib
   - SQL queries on SQLite database for aggregated insights
4. **Interactive Visual Analytics**: Folium maps for launch site proximity analysis + Plotly Dash dashboard
5. **Predictive Analysis**: 4 classifiers (Logistic Regression, SVM, Decision Tree, KNN) tuned via GridSearchCV with 10-fold CV

## Technologies
- Python 3, pandas, NumPy
- matplotlib, seaborn, Plotly, Folium
- scikit-learn (GridSearchCV, StandardScaler)
- SQLite, BeautifulSoup, requests
- Plotly Dash

## Author
**Om Srivastava** — MCA (AI & Data Science), Manipal University Jaipur

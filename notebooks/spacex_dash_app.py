# spacex_dash_app.py — Plotly Dash interactive dashboard for SpaceX launch analysis
# This is the standalone dashboard application required for Module 3 of the IBM Applied DS Capstone.
# It provides two interactive visualizations:
# 1. A pie chart showing success counts (filterable by launch site)
# 2. A scatter plot showing payload mass vs. outcome (filterable by site and payload range)

import pandas as pd
from dash import Dash, html, dcc
from dash.dependencies import Input, Output
import plotly.express as px

# Read the SpaceX dataset — using the same IBM-hosted CSV as the other notebooks
# to ensure data consistency across the entire capstone pipeline
spacex_df = pd.read_csv(
    "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/datasets/dataset_part_2.csv"
)

# Extract unique launch sites for the dropdown — sorted for consistent UI ordering
launch_sites = sorted(spacex_df['LaunchSite'].unique().tolist())

# Compute payload range for the slider — dynamic so it adapts to data updates
min_payload = int(spacex_df['PayloadMass'].min())
max_payload = int(spacex_df['PayloadMass'].max())

# Initialize the Dash app
app = Dash(__name__)

app.layout = html.Div([
    html.H1(
        'SpaceX Launch Records Dashboard',
        style={'textAlign': 'center', 'color': '#503D36', 'fontSize': 40}
    ),

    # Dropdown for launch site selection — "ALL" option shows aggregate view
    dcc.Dropdown(
        id='site-dropdown',
        options=[{'label': 'All Sites', 'value': 'ALL'}] +
                [{'label': site, 'value': site} for site in launch_sites],
        value='ALL',
        placeholder='Select a Launch Site here',
        searchable=True
    ),

    html.Br(),

    # Pie chart — dynamically updates based on dropdown selection
    html.Div(dcc.Graph(id='success-pie-chart')),

    html.Br(),

    html.P("Payload range (Kg):"),

    # Range slider for payload mass filtering
    # Step of 1000 keeps the slider manageable without too many discrete stops
    dcc.RangeSlider(
        id='payload-slider',
        min=0,
        max=10000,
        step=1000,
        marks={i: f'{i}' for i in range(0, 10001, 2500)},
        value=[min_payload, max_payload]
    ),

    # Scatter chart — shows payload vs outcome with booster version color coding
    html.Div(dcc.Graph(id='success-payload-scatter-chart')),
])


# Callback for the pie chart
@app.callback(
    Output('success-pie-chart', 'figure'),
    Input('site-dropdown', 'value')
)
def get_pie_chart(entered_site):
    """
    When 'ALL' is selected: show total successful launches per site (pie slices = sites).
    When a specific site is selected: show success vs failure ratio for that site only.
    """
    if entered_site == 'ALL':
        # Aggregate success counts across all sites
        fig = px.pie(
            spacex_df[spacex_df['Class'] == 1],
            names='LaunchSite',
            title='Total Success Launches by All Sites'
        )
    else:
        # Filter to selected site, then show success/failure split
        filtered_df = spacex_df[spacex_df['LaunchSite'] == entered_site]
        fig = px.pie(
            filtered_df,
            names='Class',
            title=f'Total Success Launches for site {entered_site}'
        )
    return fig


# Callback for the scatter chart
@app.callback(
    Output('success-payload-scatter-chart', 'figure'),
    [Input('site-dropdown', 'value'),
     Input('payload-slider', 'value')]
)
def get_scatter_chart(entered_site, payload_range):
    """
    Scatter plot of PayloadMass vs Class, colored by Booster Version.
    Filters by selected site (or all) and payload range from the slider.
    """
    # Apply payload range filter first — this is always active regardless of site selection
    low, high = payload_range
    mask = (spacex_df['PayloadMass'] >= low) & (spacex_df['PayloadMass'] <= high)
    filtered_df = spacex_df[mask]

    if entered_site != 'ALL':
        filtered_df = filtered_df[filtered_df['LaunchSite'] == entered_site]

    # Color by BoosterVersion to reveal version-specific patterns in landing success
    fig = px.scatter(
        filtered_df,
        x='PayloadMass',
        y='Class',
        color='BoosterVersion',
        title=f'Correlation between Payload and Success for {"All Sites" if entered_site == "ALL" else entered_site}',
        labels={'PayloadMass': 'Payload Mass (kg)', 'Class': 'Launch Outcome'}
    )
    return fig


# Standard Python entry point — debug=False for production use
if __name__ == '__main__':
    app.run(debug=False, port=8050)

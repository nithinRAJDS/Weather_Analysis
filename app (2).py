import streamlit as st
import pandas as pd
import json
from pathlib import Path
import plotly.express as px

st.set_page_config(page_title="Berlin Weather Dashboard 2024", layout="wide")
st.title("🌤️ Berlin Weather Dashboard 2024")

# Load Data
BASE_DIR = Path(__file__).resolve().parent
json_path = BASE_DIR / "data/raw/openmeteo/weather_Berlin_2024.json"
if json_path.exists():

    raw_data = json.loads(json_path.read_text())
    df = pd.DataFrame(raw_data['daily'])

    df['time'] = pd.to_datetime(df['time'])

    # Sidebar filters
    st.sidebar.header("Filter Options")

    min_date = df['time'].min().date()
    max_date = df['time'].max().date()

    selected_dates = st.sidebar.date_input(
        "Select Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    if len(selected_dates) != 2:
        st.info("Please select two dates.")
        st.stop()

    start_date, end_date = selected_dates

    # Filter data
    filtered_df = df[
        (df['time'].dt.date >= start_date) &
        (df['time'].dt.date <= end_date)
    ]

    # Key metrics
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Avg Mean Temp",
        f"{filtered_df['temperature_2m_mean'].mean():.1f} °C"
    )

    col2.metric(
        "Max Temp Recorded",
        f"{filtered_df['temperature_2m_max'].max():.1f} °C"
    )

    col3.metric(
        "Total Precipitation",
        f"{filtered_df['precipitation_sum'].sum():.1f} mm"
    )

else:
    st.error("Weather dataset not found.")
    # Temperature Chart
    st.subheader("Temperature Trends")
    fig = px.line(filtered_df, x='time', y=['temperature_2m_max', 'temperature_2m_mean', 'temperature_2m_min'],
                  labels={'value': 'Temperature (°C)', 'time': 'Date', 'variable': 'Metric'},
                  title="Daily Temperature Variations")
    st.plotly_chart(fig, use_container_width=True)

    # Data Table preview
    st.subheader("Raw Data")
    st.dataframe(filtered_df)
else:
    st.error("Weather dataset not found. Please run the notebook data fetching cells first.")

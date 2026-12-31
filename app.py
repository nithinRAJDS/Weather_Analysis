import streamlit as st
import pandas as pd
import json
import requests
from pathlib import Path

st.set_page_config(
    page_title="Berlin Weather Dashboard 2024",
    page_icon="☔",
    layout="wide"
)

st.title("☔ Berlin Weather Dashboard 2024")

# Fallback fetch logic if files are missing
def fetch_live_data():
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": 52.52,
        "longitude": 13.41,
        "start_date": "2024-01-01",
        "end_date": "2024-12-31",
        "daily": "temperature_2m_max,temperature_2m_min,temperature_2m_mean,precipitation_sum,wind_speed_10m_max,sunshine_duration",
        "timezone": "UTC"
    }
    try:
        res = requests.get(url, params=params, timeout=30)
        res.raise_for_status()
        return pd.DataFrame(res.json()["daily"])
    except Exception as e:
        st.error(f"Failed live data download: {e}")
        return None

# Robust file-searching
BASE_DIR = Path(__file__).resolve().parent
possible_paths = [
    BASE_DIR / "data/raw/openmeteo/weather_Berlin_2024.json",
    BASE_DIR / "berlin_weather_2024.csv",
    Path("/content/data/raw/openmeteo/weather_Berlin_2024.json"),
    Path("/content/berlin_weather_2024.csv"),
    Path("data/raw/openmeteo/weather_Berlin_2024.json"),
    Path("berlin_weather_2024.csv")
]

data_path = None
for path in possible_paths:
    if path.exists():
        data_path = path
        break

df = None
if data_path:
    try:
        if data_path.suffix == ".json":
            with open(data_path, "r", encoding="utf-8") as file:
                raw_data = json.load(file)
            df = pd.DataFrame(raw_data["daily"])
        elif data_path.suffix == ".csv":
            df = pd.read_csv(data_path)
    except Exception as e:
        st.warning(f"Could not load file from {data_path}: {e}")

if df is None:
    st.info("Dataset not found locally. Fetching latest data from Open-Meteo API...")
    df = fetch_live_data()

if df is None:
    st.error("Could not load weather data from files or API.")
    st.stop()

df["time"] = pd.to_datetime(df["time"])

# Validate required columns
required_columns = [
    "time",
    "temperature_2m_mean",
    "temperature_2m_max",
    "temperature_2m_min",
    "precipitation_sum"
]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    st.error(f"Missing dataset columns: {missing_columns}")
    st.stop()

if df.empty or df["time"].isna().all():
    st.error("The weather dataset contains no valid dates.")
    st.stop()

# Sidebar filters
st.sidebar.header("Filter Options")

min_date = df["time"].min().date()
max_date = df["time"].max().date()

selected_dates = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if len(selected_dates) != 2:
    st.info("Please select a start date and an end date.")
    st.stop()

start_date, end_date = selected_dates

# Filter data
filtered_df = df[
    (df["time"].dt.date >= start_date) &
    (df["time"].dt.date <= end_date)
].copy()

if filtered_df.empty:
    st.warning("No weather data available for this date range.")
    st.stop()

# Convert weather measurements to numeric
numeric_columns = [
    "temperature_2m_mean",
    "temperature_2m_max",
    "temperature_2m_min",
    "precipitation_sum"
]

for col in numeric_columns:
    filtered_df[col] = pd.to_numeric(
        filtered_df[col], errors="coerce"
    )

# Key metrics
st.subheader("Weather Overview")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Average Temperature",
    f"{filtered_df['temperature_2m_mean'].mean():.1f} °C"
)

col2.metric(
    "Maximum Temperature",
    f"{filtered_df['temperature_2m_max'].max():.1f} °C"
)

col3.metric(
    "Total Precipitation",
    f"{filtered_df['precipitation_sum'].sum():.1f} mm"
)

# Temperature chart
st.subheader("Temperature Trends")

chart_df = filtered_df.set_index("time")[
    [
        "temperature_2m_max",
        "temperature_2m_mean",
        "temperature_2m_min"
    ]
]

st.line_chart(chart_df)

# Precipitation chart
st.subheader("Daily Precipitation")

precipitation_df = filtered_df.set_index("time")[
    ["precipitation_sum"]
]

st.bar_chart(precipitation_df)

# Dataset preview
st.subheader("Weather Dataset")

st.dataframe(
    filtered_df,
    use_container_width=True
)

st.download_button(
    label="Download Filtered Data",
    data=filtered_df.to_csv(index=False),
    file_name="berlin_weather_filtered.csv",
    mime="text/csv"
)

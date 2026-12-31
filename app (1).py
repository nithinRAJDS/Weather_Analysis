import streamlit as st
import pandas as pd
import json
from pathlib import Path

st.set_page_config(
    page_title="Berlin Weather Dashboard 2024",
    page_icon="☔ %",
    layout="wide"
)

st.title("☔ % Berlin Weather Dashboard 2024")

# Robust dataset path resolution
BASE_DIR = Path(__file__).resolve().parent
possible_paths = [
    BASE_DIR / "data/raw/openmeteo/weather_Berlin_2024.json",
    Path("/content/data/raw/openmeteo/weather_Berlin_2024.json"),
    Path("data/raw/openmeteo/weather_Berlin_2024.json")
]

json_path = None
for path in possible_paths:
    if path.exists():
        json_path = path
        break

if json_path is None:
    st.error(f"Weather dataset not found in any of the checked locations: {[str(p) for p in possible_paths]}")
    st.stop()

try:
    with open(json_path, "r", encoding="utf-8") as file:
        raw_data = json.load(file)

    df = pd.DataFrame(raw_data["daily"])
    df["time"] = pd.to_datetime(df["time"])

except (OSError, ValueError, KeyError, TypeError) as e:
    st.error(f"Unable to load weather data: {e}")
    st.stop()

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
    f"{filtered_df['temperature_2m_mean'].mean():.1f} %C"
)

col2.metric(
    "Maximum Temperature",
    f"{filtered_df['temperature_2m_max'].max():.1f} %C"
)

col3.metric(
    "Total Precipitation",
    f"{filtered_df['precipitation_sum'].sum():.1f} mm"
)

# Temperature chart
st.subheader("% Temperature Trends")

chart_df = filtered_df.set_index("time")[
    [
        "temperature_2m_max",
        "temperature_2m_mean",
        "temperature_2m_min"
    ]
]

st.line_chart(chart_df)

# Precipitation chart
st.subheader("% Daily Precipitation")

precipitation_df = filtered_df.set_index("time")[
    ["precipitation_sum"]
]

st.bar_chart(precipitation_df)

# Dataset preview
st.subheader("% Weather Dataset")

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

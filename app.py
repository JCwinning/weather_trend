import streamlit as st
import pandas as pd
import requests
import altair as alt
import folium
from streamlit_folium import st_folium
from geopy.geocoders import Nominatim
import re
import json
import os
from language import get_text, get_available_languages
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables from .env file
load_dotenv()


def contains_chinese(text):
    """
    Check if text contains Chinese characters (including CJK Unified Ideographs)
    """
    # Extended CJK Unified Ideographs range for better Chinese character detection
    chinese_pattern = re.compile(
        r"[\u4e00-\u9fff\u3400-\u4dbf\U00020000-\U0002a6df\U0002a700-\U0002b73f\U0002b740-\U0002b81f\U0002b820-\U0002ceaf\uf900-\ufaff\U0002f800-\U0002fa1f]"
    )
    return bool(chinese_pattern.search(text))


# Function to get coordinates for a city
# Chinese city name to English mapping for better geocoding
CHINESE_CITY_MAPPING = {
    "纽约": "New York",
    "东京": "Tokyo",
    "伦敦": "London",
    "巴黎": "Paris",
    "洛杉矶": "Los Angeles",
    "悉尼": "Sydney",
    "多伦多": "Toronto",
    "温哥华": "Vancouver",
    "旧金山": "San Francisco",
    "西雅图": "Seattle",
    "芝加哥": "Chicago",
    "波士顿": "Boston",
    "迈阿密": "Miami",
    "拉斯维加斯": "Las Vegas",
    "休斯顿": "Houston",
    "达拉斯": "Dallas",
    "亚特兰大": "Atlanta",
    "费城": "Philadelphia",
    "凤凰城": "Phoenix",
    "圣地亚哥": "San Diego",
    "圣何塞": "San Jose",
    "奥斯汀": "Austin",
    "杰克逊维尔": "Jacksonville",
    "印第安纳波利斯": "Indianapolis",
    "哥伦布": "Columbus",
    "夏洛特": "Charlotte",
    "旧金山区": "San Francisco",  # Alternative name
    "纽约市": "New York",
    "东京都": "Tokyo",
    "伦敦市": "London",
    "巴黎市": "Paris",
    "澳洲悉尼": "Sydney",
    "加拿大多伦多": "Toronto",
    "加拿大温哥华": "Vancouver",
}


def get_coordinates(city_name):
    """
    Enhanced geocoding function with multiple fallback strategies for Chinese city names
    """
    city_name = city_name.strip()

    # Strategy 1: If Chinese input, try mapped English name first
    if contains_chinese(city_name):
        # Check if we have a direct mapping
        if city_name in CHINESE_CITY_MAPPING:
            english_name = CHINESE_CITY_MAPPING[city_name]
            return _try_geocoding_sources(english_name, city_name)

        # Try direct Chinese geocoding with multiple language parameters
        return _try_geocoding_sources(city_name, city_name)

    # Strategy 2: English input - normal geocoding
    return _try_geocoding_sources(city_name, city_name)


def _try_geocoding_sources(search_name, original_name):
    """
    Try multiple geocoding sources and language parameters
    """
    # Try sequence of language parameters for better coverage
    language_codes = ["zh-CN", "zh-TW", "zh", "en"]

    for lang_code in language_codes:
        # Try Open-Meteo API
        url = f"https://geocoding-api.open-meteo.com/v1/search?name={search_name}&count=5&language={lang_code}&format=json"
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                if "results" in data and len(data["results"]) > 0:
                    # Use the first result for best match
                    location = data["results"][0]
                    print(
                        f"✅ Found {search_name} with {lang_code}: {location['name']}"
                    )
                    return location["latitude"], location["longitude"]
        except Exception as e:
            print(f"Open-Meteo error with {lang_code}: {e}")
            continue

    # Fallback to Nominatim (geopy)
    try:
        geolocator = Nominatim(user_agent="weather_app", timeout=10)
        location = geolocator.geocode(original_name, exactly_one=True, timeout=10)
        if location:
            print(f"✅ Found {original_name} with Nominatim: {location.address}")
            return location.latitude, location.longitude
    except Exception as e:
        print(f"Nominatim error: {e}")

    # Final fallback: Try English name if original was Chinese
    if contains_chinese(original_name) and original_name in CHINESE_CITY_MAPPING:
        try:
            geolocator = Nominatim(user_agent="weather_app", timeout=10)
            location = geolocator.geocode(
                CHINESE_CITY_MAPPING[original_name], exactly_one=True, timeout=10
            )
            if location:
                print(
                    f"✅ Found mapped English name: {CHINESE_CITY_MAPPING[original_name]}"
                )
                return location.latitude, location.longitude
        except Exception as e:
            print(f"Final fallback error: {e}")

    print(f"❌ Geocoding failed for: {original_name}")
    return None, None


def get_city_name(latitude, longitude):
    """
    Enhanced reverse geocoding with multiple fallback strategies
    """
    # Try Nominatim first with different address detail levels
    try:
        geolocator = Nominatim(user_agent="weather_app", timeout=10)

        # Try with different zoom levels to get different levels of detail
        for zoom_level in [10, 12, 14, 16]:
            try:
                location = geolocator.reverse(
                    (latitude, longitude),
                    exactly_one=True,
                    timeout=10,
                    zoom=zoom_level,
                    language='en'
                )
                if location:
                    # Try multiple address components in order of preference
                    address = location.raw.get("address", {})
                    city_name = (
                        address.get("city") or
                        address.get("town") or
                        address.get("village") or
                        address.get("municipality") or
                        address.get("county") or
                        address.get("state") or
                        address.get("country")
                    )
                    if city_name:
                        return city_name
            except Exception:
                continue

    except Exception as e:
        print(f"Nominatim reverse geocoding failed for coordinates {latitude}, {longitude}: {e}")

    # Fallback 1: Try Open-Meteo's reverse geocoding API
    try:
        url = f"https://geocoding-api.open-meteo.com/v1/reverse?latitude={latitude}&longitude={longitude}&timezone=auto&format=json"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if "address" in data:
                address = data["address"]
                city_name = (
                    address.get("city") or
                    address.get("town") or
                    address.get("village") or
                    address.get("name")
                )
                if city_name:
                    return city_name
    except Exception as e:
        print(f"Open-Meteo reverse geocoding failed: {e}")

    # Fallback 2: Try to find nearest city using Open-Meteo search
    try:
        url = f"https://geocoding-api.open-meteo.com/v1/search?latitude={latitude}&longitude={longitude}&count=1&format=json"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if "results" in data and len(data["results"]) > 0:
                result = data["results"][0]
                return result.get("name", f"Location ({latitude:.2f}, {longitude:.2f})")
    except Exception as e:
        print(f"Open-Meteo nearest city search failed: {e}")

    # Final fallback: Return a descriptive location name
    return f"Location ({latitude:.2f}, {longitude:.2f})"


# Function to get weather data
def get_weather_data(latitude, longitude):
    url = f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&daily=weathercode,temperature_2m_max,windspeed_10m_max,precipitation_probability_max&past_days=7&forecast_days=5&timezone=auto"

    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        # Basic check if data looks valid
        if "daily" in data and "time" in data["daily"]:
            return data
    # Log error for debugging
    elif response.status_code != 200:
        st.error(f"{get_text('error_api_request', st.session_state.language)} {response.status_code}")
        st.error(f"Response: {response.text}")

    return None


def get_air_quality_data(latitude, longitude):
    lat_rounded = round(latitude, 2)
    lon_rounded = round(longitude, 2)
    url = f"https://air-quality-api.open-meteo.com/v1/air-quality?latitude={lat_rounded}&longitude={lon_rounded}&hourly=pm2_5&past_days=7&forecast_days=5&timezone=auto"
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        if "hourly" in data and "time" in data["hourly"]:
            return data
    return None


# WMO Weather interpretation codes
WMO_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Drizzle: Light intensity",
    53: "Drizzle: Moderate intensity",
    55: "Drizzle: Dense intensity",
    56: "Freezing Drizzle: Light intensity",
    57: "Freezing Drizzle: Dense intensity",
    61: "Rain: Slight intensity",
    63: "Rain: Moderate intensity",
    65: "Rain: Heavy intensity",
    66: "Freezing Rain: Light intensity",
    67: "Freezing Rain: Heavy intensity",
    71: "Snow fall: Slight intensity",
    73: "Snow fall: Moderate intensity",
    75: "Snow fall: Heavy intensity",
    77: "Snow grains",
    80: "Rain showers: Slight",
    81: "Rain showers: Moderate",
    82: "Rain showers: Violent",
    85: "Snow showers: Slight",
    86: "Snow showers: Heavy",
    95: "Thunderstorm: Slight or moderate",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


def get_weather_icon(condition_text):
    """
    Return weather emoji icon based on condition text
    """
    condition_lower = condition_text.lower()

    if "clear sky" in condition_lower or "mainly clear" in condition_lower:
        return "☀️"
    elif "partly cloudy" in condition_lower:
        return "⛅"
    elif "overcast" in condition_lower:
        return "☁️"
    elif "fog" in condition_lower:
        return "🌫️"
    elif "drizzle" in condition_lower:
        return "🌦️"
    elif "rain" in condition_lower and "freezing" in condition_lower:
        return "🧊"
    elif "rain" in condition_lower:
        if "slight" in condition_lower:
            return "🌦️"
        elif "heavy" in condition_lower:
            return "🌧️"
        else:
            return "🌧️"
    elif "snow" in condition_lower:
        if "showers" in condition_lower:
            return "🌨️"
        else:
            return "❄️"
    elif "snow grains" in condition_lower:
        return "🌨️"
    elif "thunderstorm" in condition_lower:
        return "⛈️"
    else:
        return "🌈"  # Default rainbow for unknown conditions


def calculate_y_axis_range(temperatures):
    """
    Calculate optimal Y-axis range with padding
    """
    if len(temperatures) == 0:
        return [0, 30]  # Default range

    temp_min = min(temperatures)
    temp_max = max(temperatures)
    temp_range = temp_max - temp_min

    # Add 10% padding on both ends
    if temp_range < 5:  # For small temperature variations
        padding = 3
    else:
        padding = temp_range * 0.1

    y_min = max(temp_min - padding, temp_min - 10)  # Minimum padding of 10 degrees
    y_max = temp_max + padding

    # Round to nice numbers
    y_min = round(y_min * 2) / 2 - 0.5  # Round down to nearest 0.5
    y_max = round(y_max * 2) / 2 + 0.5  # Round up to nearest 0.5

    return [y_min, y_max]


def get_pm25_color(value):
    """
    Return color based on PM2.5 air quality classification (US EPA standards)
    with optimized colors for both light and dark modes
    Good: 0-12, Moderate: 12.1-35.4, Unhealthy for Sensitive Groups: 35.5-55.4,
    Unhealthy: 55.5-150.4, Very Unhealthy: 150.5-250.4, Hazardous: 250.5+
    """
    if pd.isna(value):
        return "background-color: #F5F5F5; color: black; font-weight: 500"

    if value <= 12:
        return "background-color: #2E7D32; color: white; font-weight: 500"  # Deeper green - Good
    elif value <= 35.4:
        return "background-color: #A5D6A7; color: black; font-weight: 500"  # Light green - Moderate
    elif value <= 55.4:
        return "background-color: #FBC02D; color: black; font-weight: 500"  # Darker yellow - Unhealthy for Sensitive Groups
    elif value <= 150.4:
        return "background-color: #FF9800; color: white; font-weight: 500"  # Darker orange - Unhealthy
    elif value <= 250.4:
        return "background-color: #F44336; color: white; font-weight: 500"  # Darker red - Very Unhealthy
    else:
        return "background-color: #B71C1C; color: white; font-weight: 500"  # Very dark red - Hazardous


def get_rain_color(value):
    """
    Return color based on rain probability with optimized colors for both light and dark modes
    Low: <50% - neutral gray, Medium: 50-79% - amber, High: >=80% - red
    """
    if pd.isna(value):
        return "background-color: #F5F5F5; color: white; font-weight: 500"

    if value >= 80:
        return "background-color: #E53935; color: white; font-weight: 500"  # Material Design red - High probability
    elif value >= 50:
        return "background-color: #FB8C00; color: white; font-weight: 500"  # Material Design amber - Medium probability
    else:
        return "background-color: #757575; color: white; font-weight: 500"  # Material Design gray - Low probability


def get_ai_weather_recommendation(weather_df, city_name, language="en"):
    """
    Get AI weather summary and dress suggestions using OpenAI client library with ModelScope
    """
    try:
        # Get ModelScope API key from environment variable
        api_key = os.getenv("modelscope")
        if not api_key:
            return "ModelScope API key not found. Please set modelscope environment variable."

        # Initialize OpenAI client with ModelScope configuration
        client = OpenAI(
            base_url='https://api-inference.modelscope.cn/v1',
            api_key=api_key
        )

        # Get column translations based on language
        if language == "zh":
            col_labels = {
                'date_label': '日期',
                'temp_label': '温度',
                'weather_label': '天气',
                'wind_label': '风速',
                'rain_label': '降雨概率',
                'pm25_label': 'PM2.5'
            }
        else:
            col_labels = {
                'date_label': 'Date',
                'temp_label': 'Temperature',
                'weather_label': 'Weather',
                'wind_label': 'Wind Speed',
                'rain_label': 'Rain Probability',
                'pm25_label': 'PM2.5'
            }

        # Prepare weather data summary with translated column names
        weather_summary = f"Weather data for {city_name}:\n\n"
        # Get today's date for highlighting
        today = pd.to_datetime("today").date()
        today_str = today.strftime('%Y-%m-%d')
        for _, row in weather_df.iterrows():
            # Handle different column names based on language
            if language == "zh":
                # Chinese column names
                date_col = '日期'
                temp_col = '温度'
                weather_col = '天气'
                wind_col = '风速'
                rain_col = '降雨概率'
                pm25_col = 'PM2.5'

                # Get date value
                date_val = row[date_col] if date_col in row else None
                if pd.notna(date_val):
                    date_str = date_val.strftime('%Y-%m-%d')
                else:
                    date_str = 'Unknown'
            else:
                # English column names (may be translated or original)
                date_col = 'Date'
                temp_col = 'Temperature'
                weather_col = 'Weather'
                wind_col = 'Wind Speed'
                rain_col = 'Rain Probability'
                pm25_col = 'PM2.5'

                # Try to find the date column (could be translated)
                date_val = None
                for col in weather_df.columns:
                    if 'Date' in col or '日期' in col:
                        date_val = row[col]
                        break
                if pd.notna(date_val):
                    date_str = date_val.strftime('%Y-%m-%d')
                else:
                    date_str = 'Unknown'

            temp = row.get(temp_col, 'N/A')
            weather = row.get(weather_col, 'N/A')
            wind = row.get(wind_col, 'N/A')
            rain = row.get(rain_col, 'N/A')
            pm25 = row.get(pm25_col, 'N/A')

            weather_summary += f"{col_labels['date_label']}: {date_str}\n"
            weather_summary += f"{col_labels['temp_label']}: {temp}°C\n"
            weather_summary += f"{col_labels['weather_label']}: {weather}\n"
            weather_summary += f"{col_labels['wind_label']}: {wind} km/h\n"
            weather_summary += f"{col_labels['rain_label']}: {rain}%\n"
            if pm25 != 'N/A':
                weather_summary += f"{col_labels['pm25_label']}: {pm25} µg/m³\n"
            weather_summary += "\n"

        # Determine response language
        response_language = "Chinese" if language == "zh" else "English"

        # Create the prompt
        prompt = f"""
        Based on the following weather data, please provide a comprehensive weather summary and dress recommendations.

        {weather_summary}

        Today is {today_str}.This data includes 7 days of historical weather data and 5 days of future forecast. The most recent dates are typically at the top.

        Please respond in {response_language}. Include:
        1. Brief analysis of historical weather patterns (last 7 days)
        2. Detailed forecast summary for the upcoming 5 days
        3. Dress recommendations for the different weather conditions
        4. Outdoor activity suggestions or warnings for the forecast period

        Keep the response concise but informative (around 100-200 words).
        """

        # Create chat completion using OpenAI client
        response = client.chat.completions.create(
            model='deepseek-ai/DeepSeek-V3.2-Exp',
            messages=[
                {
                    'role': 'user',
                    'content': prompt
                }
            ],
            max_tokens=500,
            temperature=0.7
        )

        # Extract and return the response content
        return response.choices[0].message.content

    except Exception as e:
        return f"Error getting AI recommendations: {str(e)}"


def main():
    st.set_page_config(
        layout="wide",
        page_title="Weather Forecast App",
        page_icon="https://cdn-icons-png.flaticon.com/512/1163/1163661.png",
    )

    # Initialize language session state
    if "language" not in st.session_state:
        st.session_state.language = "en"

    # Add custom CSS for language toggle positioning and sidebar width
    st.markdown(
        """
    <style>
    .block-container {
        padding-top: 3rem;
    }
    .language-toggle {
        position: absolute;
        top: 3.5rem;
        right: 1rem;
        z-index: 999;
    }
    .stSidebar {
        width: 600px !important;
    }
    </style>
    """,
        unsafe_allow_html=True,
    )

    if "city" not in st.session_state:
        st.session_state.city = "Shenzhen"
    if "lat" not in st.session_state:
        st.session_state.lat = 22.542883
    if "lon" not in st.session_state:
        st.session_state.lon = 114.062996
    if "update_weather" not in st.session_state:
        st.session_state.update_weather = True
    if "zoom" not in st.session_state:
        st.session_state.zoom = 5

    # Language toggle buttons in top-right corner using st.markdown for better positioning
    _, _, lang_col3 = st.columns([6, 3, 1])
    with lang_col3:
        current_lang_text = get_text("language_toggle_zh", st.session_state.language) if st.session_state.language == "en" else get_text("language_toggle_en", st.session_state.language)
        if st.button(current_lang_text, key="language_toggle", help="Switch Language / 切换语言"):
            st.session_state.language = "zh" if st.session_state.language == "en" else "en"
            st.rerun()

    st.title(get_text("app_title", st.session_state.language))

    # Left Side Panel
    st.sidebar.header(get_text("sidebar_header", st.session_state.language))
    # st.sidebar.caption("支持中文城市名 | Supports Chinese city names")

    # Use a form to prevent auto-refresh when typing
    with st.sidebar.form(key="city_form"):
        city_input = st.text_input(
            get_text('city_input_placeholder', st.session_state.language),
            value=st.session_state.city
        )
        submitted = st.form_submit_button(get_text("get_weather_button", st.session_state.language))

        if submitted:
            st.session_state.update_weather = True
            if city_input:
                lat, lon = get_coordinates(city_input)
                if lat is not None and lon is not None:
                    st.session_state.lat = lat
                    st.session_state.lon = lon
                    st.session_state.city = city_input

    with st.sidebar:
        m = folium.Map(
            location=[st.session_state.lat, st.session_state.lon],
            zoom_start=st.session_state.zoom,
            attributionControl=False,
            # tiles="",
            # attr="",  # <- removes attribution text
        )
        folium.Marker(
            [st.session_state.lat, st.session_state.lon], popup=st.session_state.city
        ).add_to(m)
        map_data = st_folium(m, use_container_width=True, height=400)

    if map_data:
        if map_data["last_clicked"]:
            st.session_state.update_weather = True
            lat, lon = map_data["last_clicked"]["lat"], map_data["last_clicked"]["lng"]
            city_name = get_city_name(lat, lon)
            if city_name:
                st.session_state.lat = lat
                st.session_state.lon = lon
                st.session_state.city = city_name
                st.session_state.zoom = map_data["zoom"]
                st.rerun()
    if st.session_state.update_weather:
        weather_data = get_weather_data(st.session_state.lat, st.session_state.lon)
        air_quality_data = get_air_quality_data(
            st.session_state.lat, st.session_state.lon
        )
        if weather_data:
            # Process daily data
            daily_data = weather_data["daily"]
            conditions = [
                WMO_CODES.get(code, "Unknown") for code in daily_data["weathercode"]
            ]
            weather_icons = [get_weather_icon(condition) for condition in conditions]

            df = pd.DataFrame(
                {
                    "Date": pd.to_datetime(daily_data["time"]),
                    "Temperature": daily_data["temperature_2m_max"],
                    "Weather": weather_icons,
                    "Wind Speed": daily_data["windspeed_10m_max"],
                    "Rain Probability": daily_data["precipitation_probability_max"],
                }
            )
            # Add Day column after Date column
            df.insert(1, "Day", df["Date"].dt.strftime("%a"))

            if air_quality_data:
                # Process hourly data for PM2.5
                hourly_aq_data = air_quality_data["hourly"]
                df_hourly_aq = pd.DataFrame(
                    {
                        "time": pd.to_datetime(hourly_aq_data["time"]),
                        "PM2.5": hourly_aq_data["pm2_5"],
                    }
                )

                # Resample hourly PM2.5 to daily mean
                df_daily_aq = (
                    df_hourly_aq.set_index("time").resample("D").mean().reset_index()
                )
                df_daily_aq["Date"] = pd.to_datetime(df_daily_aq["time"].dt.date)

                # Merge daily PM2.5 with the main dataframe
                df = pd.merge(df, df_daily_aq[["Date", "PM2.5"]], on="Date", how="left")

            df = df.sort_values(by="Date", ascending=False)
            df.reset_index(drop=True, inplace=True)

            # Right Side Panel
            st.header(f"{get_text('weather_trends_title', st.session_state.language)} {st.session_state.city}")

            # Line Chart - Optimized for faster rendering
            # Calculate dynamic Y-axis range once
            y_min, y_max = calculate_y_axis_range(df["Temperature"].tolist())

            # Add period classification (past/future) - optimized
            today = pd.to_datetime("today").date()
            df["Period"] = df["Date"].dt.date.apply(
                lambda x: "Past" if x <= today else "Future"
            )

            # Prepare static tooltip fields once
            tooltip_fields = ["Date", "Temperature", "Weather", "Wind Speed", "Rain Probability"]
            if "PM2.5" in df.columns:
                tooltip_fields.append("PM2.5")

            # Create a single chart with conditional styling - much faster than two charts
            chart = (
                alt.Chart(df)
                .mark_line(point=True, color="#1f77b4", strokeWidth=2)
                .encode(
                    x=alt.X("Date:T",
                           title=get_text("chart_title_date", st.session_state.language),
                           axis=alt.Axis(format="%m/%d", labelAngle=0, labelPadding=10)),
                    y=alt.Y(
                        "Temperature:Q",
                        title=get_text("chart_title_temp", st.session_state.language),
                        scale=alt.Scale(domain=[y_min, y_max]),
                        axis=alt.Axis(grid=True, gridColor="#e0e0e0"),
                    ),
                    tooltip=tooltip_fields,
                    strokeDash=alt.condition(
                        alt.datum.Period == "Future",
                        alt.value([5, 5]),  # Dotted line for future
                        alt.value([0])       # Solid line for past
                    )
                )
                .properties(
                    height=400,
                    title=f"{get_text('temperature_trend_title', st.session_state.language)} {st.session_state.city}",
                    padding={"left": 10, "top": 20, "right": 10, "bottom": 50}
                )
            )

            # Use optimized rendering settings
            st.altair_chart(chart, use_container_width=True, theme="streamlit")

            # Remove Period column from display (only needed for chart)
            table_df = (
                df.drop(columns=["Period"]) if "Period" in df.columns else df.copy()
            )

            # Weather Details Table
            st.subheader(get_text("weather_details", st.session_state.language))

            # Create a dictionary for column name translations
            column_translations = {
                "Date": get_text("table_columns.date", st.session_state.language),
                "Day": get_text("table_columns.day", st.session_state.language),
                "Temperature": get_text("table_columns.temperature", st.session_state.language),
                "Weather": get_text("table_columns.weather", st.session_state.language),
                "Wind Speed": get_text("table_columns.wind_speed", st.session_state.language),
                "Rain Probability": get_text("table_columns.rain_probability", st.session_state.language),
                "PM2.5": get_text("table_columns.pm25", st.session_state.language)
            }

            # Rename columns for display
            display_df = table_df.rename(columns=column_translations)

            def highlight_today(row):
                today = pd.to_datetime("today").date()
                date_column = column_translations["Date"]
                if row[date_column].date() == today:
                    return ["font-weight: bold; font-size: 1.5em"] * len(row)
                return [""] * len(row)

            format_dict = {
                column_translations["Date"]: "{:%Y-%m-%d}",
                column_translations["Temperature"]: "{:.1f}°C",
                column_translations["Wind Speed"]: "{:.1f} km/h",
                column_translations["Rain Probability"]: "{:.1f}%",
                column_translations["Weather"]: lambda x: x,  # Display icons as-is
            }
            if "PM2.5" in table_df.columns:
                format_dict[column_translations["PM2.5"]] = "{:.1f} µg/m³"

            # Apply styling
            styled_df = (
                display_df.style.format(format_dict)
                .apply(highlight_today, axis=1)
                .set_properties(**{"text-align": "center"})
                .set_table_styles(
                    [
                        {
                            "selector": "th",
                            "props": [("text-align", "center"), ("padding", "10px")],
                        },
                        {
                            "selector": "td",
                            "props": [("text-align", "center"), ("padding", "10px")],
                        },
                        {"selector": "", "props": [("text-align", "center")]},
                    ]
                )
            )

            # Special styling for Weather column
            styled_df = styled_df.set_properties(
                subset=[column_translations["Weather"]],
                **{
                    "font-size": "1.5em",
                    "text-align": "center",
                    "vertical-align": "middle",
                },
            )

            # Apply color coding
            styled_df = styled_df.map(get_rain_color, subset=[column_translations["Rain Probability"]])
            if "PM2.5" in display_df.columns:
                styled_df = styled_df.map(get_pm25_color, subset=[column_translations["PM2.5"]])

            # Convert to HTML with centered styling
            html_string = styled_df.hide(axis="index").to_html()
            # html_string = styled_df.to_html()
            html_string = html_string.replace(
                "<table",
                '<table style="margin-left:auto; margin-right:auto; text-align: center;"',
            )

            # ✅ Display table with custom HTML
            st.markdown(html_string, unsafe_allow_html=True)

            # AI Recommendation Button and Response
            st.markdown("---")  # Add a separator
            st.subheader(get_text("ai_button", st.session_state.language))

            # Store the table DataFrame for AI processing
            if 'ai_recommendation' not in st.session_state:
                st.session_state.ai_recommendation = None

            if st.button(get_text("ai_button", st.session_state.language), key="ai_recommendation_btn"):
                with st.spinner(get_text("ai_processing", st.session_state.language)):
                    try:
                        # Use translated display data (all 12 days: 7 historical + 5 forecast)
                        ai_df = display_df.copy()
                        ai_response = get_ai_weather_recommendation(
                            ai_df,
                            st.session_state.city,
                            st.session_state.language
                        )
                        st.session_state.ai_recommendation = ai_response
                    except Exception as e:
                        st.session_state.ai_recommendation = f"{get_text('ai_error', st.session_state.language)}: {str(e)}"

            # Display AI recommendation if available
            if st.session_state.ai_recommendation:
                st.markdown("### 🤖 AI Recommendations")
                st.markdown(st.session_state.ai_recommendation)

                # Add a clear button
                if st.button(get_text("ai_clear", st.session_state.language), key="clear_ai_btn"):
                    st.session_state.ai_recommendation = None
                    st.rerun()

        else:
            st.error(get_text("error_no_weather_data", st.session_state.language))


if __name__ == "__main__":
    main()

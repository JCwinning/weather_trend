# Weather Trend Forecast App

## Project Overview

The Weather Trend Forecast App is a comprehensive weather dashboard built with Streamlit. It provides users with:
- **7-day historical and 5-day future weather data.**
- **Interactive Map:** Click-to-select location functionality using Folium.
- **Air Quality Monitoring:** PM2.5 levels with health indicators.
- **AI Weather Recommendations:** Personalized analysis and dress suggestions using DeepSeek-V3.2 via ModelScope.
- **Bilingual Interface:** Full support for English and Chinese.

The application leverages the Open-Meteo API for weather data and ModelScope for AI insights.

## Tech Stack

- **Frontend:** Streamlit
- **Data Manipulation:** Pandas
- **Visualization:** Altair (charts), Folium (maps)
- **API Integration:** Requests, OpenAI (client for ModelScope)
- **Geocoding:** Geopy, Open-Meteo Geocoding
- **Environment:** python-dotenv

## Building and Running

### Prerequisites
- Python 3.8+
- A ModelScope API key for AI features.

### Installation

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd weather_trend
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
    *Note: `requirements.txt` includes streamlit, pandas, requests, altair, folium, streamlit-folium, geopy, python-dotenv, and openai.*

3.  **Configure Environment:**
    Create a `.env` file in the project root:
    ```env
    modelscope=your_modelscope_api_key_here
    ```

### Running the App

Execute the Streamlit application:
```bash
streamlit run app.py
```
The app will be accessible at `http://localhost:8501`.

## Development Conventions

### File Structure
- **`app.py`**: The main entry point. Handles UI rendering, state management (`st.session_state`), API calls (weather, geocoding, AI), and event logic.
- **`language.py`**: Manages internationalization. Contains the `TRANSLATIONS` dictionary and the `get_text()` helper function.
- **`.env`**: Stores sensitive configuration (API keys). **Do not commit this file.**

### Internationalization (i18n)
- All user-facing text should be retrieved through `language.py`.
- **Usage:** `get_text("key_name", st.session_state.language)`
- **Adding Translations:** Update the `TRANSLATIONS` dictionary in `language.py` with both "en" and "zh" entries. Nested keys are supported (e.g., `table_columns.date`).
- **Detection:** `app.py` contains a helper `contains_chinese()` to detect input language for geocoding strategies.

### State Management
- Streamlit's `st.session_state` is used extensively to persist data across re-runs.
- **Key State Variables:**
    - `language`: Current language code ('en' or 'zh').
    - `city`, `lat`, `lon`: Current location context.
    - `update_weather`: Trigger for fetching new data.
    - `ai_recommendation`: Caches the last AI response.

### Data Handling
- Weather data is processed into Pandas DataFrames.
- **Date Handling:** `pd.to_datetime` is used for standardized date operations.
- **Visuals:** Altair is used for the temperature trend chart, and custom HTML/CSS is used for the data table styling (color-coded cells).

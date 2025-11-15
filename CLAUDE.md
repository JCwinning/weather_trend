# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a comprehensive weather forecast application built with Streamlit that provides:

- Weather data visualization with enhanced charts (static temperature trends)
- Air quality monitoring (PM2.5 levels) with optimized color schemes
- Interactive map for location selection
- Historical (7 days past) and forecast (5 days future) weather data
- Color-coded air quality and rain probability indicators
- Weather icons for visual weather representation
- Chinese city name support (bilingual search capability)
- Enhanced table styling with today's row highlighting

## Running the Application

```bash
streamlit run app.py
```

## Installation and Dependencies

### Required Packages

Install the required Python packages:

```bash
pip install streamlit pandas requests altair folium streamlit-folium geopy
```

### Key Dependencies

- **streamlit** - Web application framework
- **pandas** - Data processing and DataFrame operations
- **requests** - HTTP client for API calls
- **altair** - Data visualization for temperature charts
- **folium** & **streamlit-folium** - Interactive maps
- **geopy** - Geocoding services (Nominatim)
- **re** - Regular expressions for Chinese character detection

## Architecture

The application consists of two main files:

### Main Application (`app.py`)

Single-file Streamlit application with the following core components:

#### Core Functions

- `get_coordinates(city_name)` - Enhanced geocoding with multiple fallback strategies for Chinese city names
- `get_weather_data(latitude, longitude)` - Fetches weather forecast from Open-Meteo API
- `get_air_quality_data(latitude, longitude)` - Retrieves PM2.5 air quality data
- `get_city_name(latitude, longitude)` - Enhanced reverse geocoding with multiple fallback strategies
- `get_weather_icon(condition_text)` - Maps weather conditions to emoji icons
- `calculate_y_axis_range(temperatures)` - Calculates optimal Y-axis range with padding
- `contains_chinese(text)` - Enhanced Chinese character detection using extended CJK ranges
- `_try_geocoding_sources(search_name, original_name)` - Multi-API fallback geocoding helper function

#### UI Functions

- `highlight_today(row)` - Highlights today's weather row in the table (defined after column translation)
- `get_pm25_color(value)` - Returns EPA-standard color coding for PM2.5 levels
- `get_rain_color(value)` - Returns color coding for rain probability

### Internationalization (`language.py`)

Separate module for bilingual support:

#### Core Functions

- `get_text(key, language)` - Retrieves translated text with nested key support
- `get_available_languages()` - Returns list of supported language codes

#### Translation Structure

- Supports nested translation keys (e.g., "table_columns.temperature")
- Automatic fallback to English if translation missing
- Current languages: English ("en"), Chinese ("zh")

### Data Processing

- Weather data includes: temperature, weather conditions with icons, wind speed, precipitation probability
- Air quality data is aggregated from hourly to daily averages
- Data visualization uses Altair for static charts and styled pandas DataFrames for tables
- Dynamic Y-axis scaling ensures all temperature data is visible
- Today's row is highlighted with larger font size

### UI Components

- Left sidebar with form-based city search (prevents auto-refresh on typing) and bilingual support
- Interactive map for location selection using Folium
- Main area displaying weather charts and detailed tables
- Weather icons in table (replacing text condition descriptions)
- Color-coded indicators for PM2.5 levels (US EPA standards) and rain probability
- Session state management for location persistence
- Language toggle button positioned in top-right corner

### Key Data Sources

- Open-Meteo API for weather forecasting (supports multiple languages)
- Open-Meteo Air Quality API for PM2.5 data
- Open-Meteo Geocoding API and Nominatim for location services
- WMO weather code interpretation with emoji icon mapping

### Styling and Layout

- Custom CSS for layout and table formatting with proper spacing
- Color functions for air quality (`get_pm25_color`) and rain probability (`get_rain_color`)
- Weather icon styling with larger font sizes
- HTML table rendering with centered styling
- Optimized color schemes for both light and dark modes
- Today's row highlighting with larger font and bold text
- Enhanced chart padding to prevent label cutoff

### Chart Features

- Static temperature trend chart (no zoom/pan) with proper axis padding
- Solid line for past dates, dotted line for future dates (from today onward)
- Dynamic Y-axis scaling with proper padding via `calculate_y_axis_range()`
- Grid lines for better readability
- Enhanced tooltips including weather icons
- Period column used internally for chart styling, removed from table display
- Horizontal date labels with padding to prevent cutoff

### Enhanced Geocoding System

- Extended CJK character detection for better Chinese language support
- Multi-language API parameter strategy (`zh-CN`, `zh-TW`, `zh`, `en`)
- Comprehensive city name mapping database (25+ major cities)
- Fallback to Nominatim when Open-Meteo fails
- Enhanced reverse geocoding with multiple zoom levels and address components
- Multiple fallback strategies: Open-Meteo reverse geocoding, nearest city search
- Enhanced error handling with debug logging and timeout protection

### Internationalization Architecture

- Separate `language.py` module with structured translation dictionaries
- Chinese city name search support (e.g., 旧金山 → San Francisco)
- Bilingual UI labels and placeholders using `get_text()` function
- Automatic language detection for API calls
- Dynamic column name translation for table display while preserving chart functionality

## Common Issues and Solutions

### Altair Chart Data Type Errors

When encountering `ValueError: Unable to determine data type for the field "日期"`:

- The issue occurs when DataFrame columns are translated but chart code still references English column names
- Solution: Ensure chart always references original English column names ("Date", "Temperature", etc.)
- The `highlight_today` function must be defined after column renaming to use translated names

### Nominatim Timeout Errors

When encountering `GeocoderUnavailable: HTTPSConnectionPool` timeouts:

- Issue: Default Nominatim timeout is too short (1 second)
- Solution: Enhanced `get_city_name()` function with 10-second timeout and multiple fallback strategies
- Fallbacks include Open-Meteo reverse geocoding and nearest city search

### UI Component Positioning

When language toggle or chart labels are cut off:

- Issue: Insufficient padding or positioning
- Solution: Adjust CSS positioning values (language button: `top: 3.5rem`, chart: `padding: {"bottom": 50}`)

## Key Implementation Details

### Column Translation Flow

1. DataFrame created with English column names
2. Chart created using English column names (preserves functionality)
3. Columns renamed for display using `column_translations`
4. `highlight_today` function defined after renaming to use translated names
5. Table styling applied to translated DataFrame

### Session State Management

Key session state variables:

- `language` - Current UI language ("en" or "zh")
- `city`, `lat`, `lon` - Current location
- `update_weather` - Flag to trigger weather data refresh
- `zoom` - Map zoom level

### Error Handling Strategy

- Multiple API fallbacks for geocoding
- Graceful degradation when services unavailable
- Debug logging for troubleshooting
- Generic location names when reverse geocoding fails

## File Structure

```
weather_trend/
├── app.py              # Main Streamlit application
├── language.py         # Internationalization and translations
├── CLAUDE.md          # This file - project guidance
├── README.md          # User documentation
└── __pycache__/       # Python bytecode cache
```
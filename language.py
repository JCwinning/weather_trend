"""
Language translations for the Weather Forecast App
Contains translation dictionaries for English and Chinese
"""

TRANSLATIONS = {
    "en": {
        "app_title": "Weather Forecast App",
        "sidebar_header": "Weather Query",
        "city_input_placeholder": "Enter a city name",
        "get_weather_button": "Get Weather",
        "weather_trends_title": "Weather Trends for",
        "temperature_trend_title": "Temperature Trend for",
        "weather_details": "Weather Details",
        "chart_title_date": "Date",
        "chart_title_temp": "Temperature (°C)",
        "table_columns": {
            "date": "Date",
            "day": "Day",
            "temperature": "Temperature",
            "weather": "Weather",
            "wind_speed": "Wind Speed",
            "rain_probability": "Rain Probability",
            "pm25": "PM2.5"
        },
        "error_no_weather_data": "Could not retrieve weather data.",
        "error_api_request": "API request failed with status code:",
        "language_toggle_en": "EN",
        "language_toggle_zh": "中文",
        "ai_button": "AI Weather Advice",
        "ai_processing": "Getting AI recommendations...",
        "ai_error": "Failed to get AI recommendations. Please try again.",
        "ai_clear": "Clear AI Recommendations"
    },
    "zh": {
        "app_title": "天气预报应用",
        "sidebar_header": "天气查询",
        "city_input_placeholder": "输入城市名",
        "get_weather_button": "获取天气",
        "weather_trends_title": "天气趋势",
        "temperature_trend_title": "温度趋势",
        "weather_details": "天气详情",
        "chart_title_date": "日期",
        "chart_title_temp": "温度 (°C)",
        "table_columns": {
            "date": "日期",
            "day": "星期",
            "temperature": "温度",
            "weather": "天气",
            "wind_speed": "风速",
            "rain_probability": "降雨概率",
            "pm25": "PM2.5"
        },
        "error_no_weather_data": "无法获取天气数据。",
        "error_api_request": "API请求失败，状态码：",
        "language_toggle_en": "EN",
        "language_toggle_zh": "中文",
        "ai_button": "AI天气建议",
        "ai_processing": "正在获取AI建议...",
        "ai_error": "获取AI建议失败。请重试。",
        "ai_clear": "清除AI建议"
    }
}

def get_text(key, language="en"):
    """
    Get translated text for the given key and language

    Args:
        key (str): Translation key (e.g., "app_title", "table_columns.temperature")
        language (str): Language code ("en" or "zh")

    Returns:
        str: Translated text or the key if not found
    """
    if language not in TRANSLATIONS:
        language = "en"

    # Handle nested keys (e.g., "table_columns.temperature")
    keys = key.split(".")
    text = TRANSLATIONS[language]

    try:
        for k in keys:
            text = text[k]
        return text
    except (KeyError, TypeError):
        # Fallback to English if translation not found
        try:
            text = TRANSLATIONS["en"]
            for k in keys:
                text = text[k]
            return text
        except (KeyError, TypeError):
            return key  # Return the key if no translation found

def get_available_languages():
    """
    Get list of available language codes

    Returns:
        list: List of available language codes
    """
    return list(TRANSLATIONS.keys())
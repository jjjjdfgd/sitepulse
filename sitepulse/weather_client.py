"""Open-Meteo Weather REST API client over HTTPS."""

from dataclasses import dataclass
import requests

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

WMO_WEATHER_CODES: dict[int, tuple[str, str]] = {
    0: ("Clear sky", "☀️"),
    1: ("Mainly clear", "🌤️"),
    2: ("Partly cloudy", "⛅"),
    3: ("Overcast", "☁️"),
    45: ("Fog", "🌫️"),
    48: ("Depositing rime fog", "🌫️"),
    51: ("Light drizzle", "🌦️"),
    53: ("Moderate drizzle", "🌦️"),
    55: ("Dense drizzle", "🌧️"),
    61: ("Slight rain", "🌦️"),
    63: ("Moderate rain", "🌧️"),
    65: ("Heavy rain", "⛈️"),
    71: ("Slight snow", "🌨️"),
    73: ("Moderate snow", "❄️"),
    75: ("Heavy snow", "❄️"),
    80: ("Slight rain showers", "🌦️"),
    81: ("Moderate rain showers", "🌧️"),
    82: ("Violent rain showers", "⛈️"),
    95: ("Thunderstorm", "⛈️"),
    96: ("Thunderstorm with slight hail", "⛈️"),
    99: ("Thunderstorm with heavy hail", "⛈️"),
}


@dataclass
class WeatherInfo:
    """Normalized current weather metrics parsed from Open-Meteo JSON."""

    latitude: float
    longitude: float
    temperature_c: float
    apparent_temp_c: float
    humidity_pct: int
    wind_speed_kmh: float
    precipitation_mm: float
    weather_code: int
    condition: str
    icon: str
    is_day: bool
    observed_at: str
    provider: str
    raw_json: dict


def decode_wmo_code(code: int) -> tuple[str, str]:
    """Map a WMO weather code to a human-readable description and emoji."""
    return WMO_WEATHER_CODES.get(code, (f"Weather code {code}", "🌡️"))


def fetch_weather(latitude: float, longitude: float, timeout: int = 10) -> WeatherInfo:
    """Fetch live weather conditions for coordinates using Open-Meteo HTTPS API."""
    params = {
        "latitude": round(latitude, 4),
        "longitude": round(longitude, 4),
        "current": (
            "temperature_2m,relative_humidity_2m,apparent_temperature,"
            "is_day,precipitation,weather_code,wind_speed_10m"
        ),
        "timezone": "auto",
    }
    resp = requests.get(OPEN_METEO_URL, params=params, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()

    current = data.get("current")
    if not isinstance(current, dict):
        raise RuntimeError("Open-Meteo response missing 'current' weather object.")

    wmo_code = int(current.get("weather_code", 0))
    condition, icon = decode_wmo_code(wmo_code)

    return WeatherInfo(
        latitude=float(data.get("latitude", latitude)),
        longitude=float(data.get("longitude", longitude)),
        temperature_c=float(current.get("temperature_2m", 0.0)),
        apparent_temp_c=float(current.get("apparent_temperature", 0.0)),
        humidity_pct=int(current.get("relative_humidity_2m", 0)),
        wind_speed_kmh=float(current.get("wind_speed_10m", 0.0)),
        precipitation_mm=float(current.get("precipitation", 0.0)),
        weather_code=wmo_code,
        condition=condition,
        icon=icon,
        is_day=bool(current.get("is_day", 1)),
        observed_at=str(current.get("time", "unknown")),
        provider="open-meteo.com",
        raw_json=data,
    )

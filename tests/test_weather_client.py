"""Unit tests for Open-Meteo Weather client and WMO code mapping."""

from unittest.mock import MagicMock, patch
import pytest
from sitepulse.weather_client import decode_wmo_code, fetch_weather


def test_decode_wmo_code():
    cond, icon = decode_wmo_code(0)
    assert cond == "Clear sky"
    assert icon == "☀️"

    cond_unknown, _ = decode_wmo_code(999)
    assert "999" in cond_unknown


@patch("sitepulse.weather_client.requests.get")
def test_fetch_weather_parses_open_meteo_json(mock_get):
    resp = MagicMock()
    resp.status_code = 200
    resp.json.return_value = {
        "latitude": 37.386,
        "longitude": -122.0838,
        "current": {
            "time": "2026-12-15T13:00",
            "temperature_2m": 21.4,
            "apparent_temperature": 20.9,
            "relative_humidity_2m": 55,
            "wind_speed_10m": 12.3,
            "precipitation": 0.0,
            "weather_code": 2,
            "is_day": 1,
        },
    }
    mock_get.return_value = resp

    weather = fetch_weather(37.386, -122.0838)
    assert weather.condition == "Partly cloudy"
    assert weather.temperature_c == 21.4
    assert weather.humidity_pct == 55
    assert weather.wind_speed_kmh == 12.3


@patch("sitepulse.weather_client.requests.get")
def test_fetch_weather_raises_on_missing_current(mock_get):
    resp = MagicMock()
    resp.json.return_value = {"latitude": 0.0}
    mock_get.return_value = resp

    with pytest.raises(RuntimeError, match="missing 'current'"):
        fetch_weather(0.0, 0.0)

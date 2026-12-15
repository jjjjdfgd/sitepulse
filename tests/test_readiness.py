"""Unit tests for SitePulse provisioning readiness evaluation."""

from sitepulse.config import AppConfig
from sitepulse.readiness import evaluate_site_readiness
from sitepulse.weather_client import WeatherInfo


def _make_weather(code=0, temp=22.0, wind=10.0, precip=0.0) -> WeatherInfo:
    return WeatherInfo(
        latitude=14.5995,
        longitude=120.9842,
        temperature_c=temp,
        apparent_temp_c=temp,
        humidity_pct=60,
        wind_speed_kmh=wind,
        precipitation_mm=precip,
        weather_code=code,
        condition="Clear sky",
        icon="☀️",
        is_day=True,
        observed_at="2026-12-15T13:00",
        provider="open-meteo.com",
        raw_json={},
    )


def test_readiness_ready_when_clear():
    cfg = AppConfig()
    res = evaluate_site_readiness(_make_weather(), cfg)
    assert res.status == "READY"
    assert res.score == 100


def test_readiness_caution_on_light_rain():
    cfg = AppConfig()
    res = evaluate_site_readiness(_make_weather(code=61, precip=1.2), cfg)
    assert res.status == "CAUTION"
    assert res.score < 100


def test_readiness_hold_on_thunderstorm_and_high_wind():
    cfg = AppConfig(max_wind_kmh=40.0, max_precip_mm=5.0)
    res = evaluate_site_readiness(_make_weather(code=95, wind=55.0, precip=12.0), cfg)
    assert res.status == "HOLD"
    assert res.score == 0

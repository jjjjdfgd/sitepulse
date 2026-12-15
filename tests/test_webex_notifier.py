"""Unit tests for Webex Teams notification formatting and delivery."""

from unittest.mock import MagicMock, patch
from sitepulse.config import AppConfig
from sitepulse.geo_client import GeoLocation
from sitepulse.readiness import ReadinessAssessment
from sitepulse.weather_client import WeatherInfo
from sitepulse.webex_notifier import send_webex_alert


def _sample_objects():
    geo = GeoLocation(
        ip="8.8.8.8",
        ip_version=4,
        city="Mountain View",
        region="California",
        country="United States",
        country_code="US",
        latitude=37.386,
        longitude=-122.0838,
        timezone="America/Los_Angeles",
        isp="Google LLC",
        asn="15169",
        provider="ipwho.is",
        raw_json={},
    )
    weather = WeatherInfo(
        latitude=37.386,
        longitude=-122.0838,
        temperature_c=20.0,
        apparent_temp_c=19.5,
        humidity_pct=50,
        wind_speed_kmh=8.0,
        precipitation_mm=0.0,
        weather_code=0,
        condition="Clear sky",
        icon="☀️",
        is_day=True,
        observed_at="2026-12-15T13:00",
        provider="open-meteo.com",
        raw_json={},
    )
    readiness = ReadinessAssessment(
        status="READY",
        score=100,
        summary="Environment clear — safe to proceed with site provisioning.",
    )
    return geo, weather, readiness


def test_webex_sim_fallback_without_credentials():
    geo, weather, readiness = _sample_objects()
    cfg = AppConfig(webex_access_token="", webex_room_id="")
    res = send_webex_alert(cfg, geo, weather, readiness, "Talento", notify=True)
    assert res.mode == "sim"
    assert res.sent is True
    assert "8.8.8.8" in res.markdown_message


@patch("sitepulse.webex_notifier.requests.post")
def test_webex_live_posts_bearer_json(mock_post):
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {"id": "webex-live-123"}
    mock_post.return_value = mock_resp

    geo, weather, readiness = _sample_objects()
    cfg = AppConfig(webex_access_token="real-token", webex_room_id="real-room")
    res = send_webex_alert(cfg, geo, weather, readiness, "Talento", notify=True)

    assert res.mode == "live"
    assert res.message_id == "webex-live-123"
    _, kwargs = mock_post.call_args
    assert kwargs["headers"]["Authorization"] == "Bearer real-token"
    assert kwargs["json"]["roomId"] == "real-room"

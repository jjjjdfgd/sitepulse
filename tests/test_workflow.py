"""End-to-end mocked workflow and Flask dashboard tests."""

from unittest.mock import MagicMock, patch
from app import app
from sitepulse.config import AppConfig
from sitepulse.workflow import run_site_check


@patch("requests.get")
def test_run_site_check_end_to_end(mock_get):
    geo_resp = MagicMock()
    geo_resp.json.return_value = {
        "ip": "8.8.8.8",
        "success": True,
        "city": "Mountain View",
        "region": "California",
        "country": "United States",
        "country_code": "US",
        "latitude": 37.386,
        "longitude": -122.0838,
        "timezone": {"id": "America/Los_Angeles"},
        "connection": {"asn": 15169, "isp": "Google LLC"},
    }

    weather_resp = MagicMock()
    weather_resp.json.return_value = {
        "latitude": 37.386,
        "longitude": -122.0838,
        "current": {
            "time": "2026-12-15T13:00",
            "temperature_2m": 22.0,
            "apparent_temperature": 21.5,
            "relative_humidity_2m": 45,
            "wind_speed_10m": 7.5,
            "precipitation": 0.0,
            "weather_code": 0,
            "is_day": 1,
        },
    }
    mock_get.side_effect = [geo_resp, weather_resp]

    cfg = AppConfig(webex_access_token="", webex_room_id="")
    report = run_site_check("8.8.8.8", engineer_name="Golpe", notify_webex=True, cfg=cfg)

    assert report.geo.city == "Mountain View"
    assert report.weather.condition == "Clear sky"
    assert report.readiness.status == "READY"
    assert report.webex.sent is True
    assert len(report.logs) == 4


def test_flask_dashboard_get_renders():
    client = app.test_client()
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"SitePulse" in resp.data


def test_flask_api_check_rejects_private_ip():
    client = app.test_client()
    resp = client.post("/api/check", json={"ip_address": "10.0.0.1"})
    assert resp.status_code == 400
    assert "non-public" in resp.get_json()["error"]

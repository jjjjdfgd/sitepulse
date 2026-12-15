"""Unit tests for IP Geolocation validation and HTTPS JSON parsing."""

from unittest.mock import MagicMock, patch
import pytest
from sitepulse.geo_client import fetch_geolocation, validate_public_ip


def test_validate_public_ip_accepts_ipv4_and_ipv6():
    assert validate_public_ip(" 8.8.8.8 ") == "8.8.8.8"
    assert validate_public_ip("2606:4700:4700::1111") == "2606:4700:4700::1111"


def test_validate_public_ip_rejects_private_and_invalid():
    with pytest.raises(ValueError, match="non-public"):
        validate_public_ip("192.168.1.10")
    with pytest.raises(ValueError, match="Invalid IPv4/IPv6"):
        validate_public_ip("not-an-ip")


@patch("sitepulse.geo_client.requests.get")
def test_fetch_geolocation_primary_ipwho_is(mock_get):
    resp = MagicMock()
    resp.status_code = 200
    resp.json.return_value = {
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
    mock_get.return_value = resp

    geo = fetch_geolocation("8.8.8.8")
    assert geo.provider == "ipwho.is"
    assert geo.city == "Mountain View"
    assert geo.country_code == "US"
    assert geo.isp == "Google LLC"
    assert geo.asn == "15169"


@patch("sitepulse.geo_client.requests.get")
def test_fetch_geolocation_falls_back_to_ipapi(mock_get):
    primary_resp = MagicMock()
    primary_resp.json.return_value = {"success": False, "message": "rate limited"}

    fallback_resp = MagicMock()
    fallback_resp.status_code = 200
    fallback_resp.json.return_value = {
        "ip": "1.1.1.1",
        "city": "Sydney",
        "region": "New South Wales",
        "country_name": "Australia",
        "country_code": "AU",
        "latitude": -33.8688,
        "longitude": 151.2093,
        "timezone": "Australia/Sydney",
        "org": "Cloudflare, Inc.",
        "asn": "AS13335",
    }
    mock_get.side_effect = [primary_resp, fallback_resp]

    geo = fetch_geolocation("1.1.1.1")
    assert geo.provider == "ipapi.co"
    assert geo.city == "Sydney"
    assert geo.country_code == "AU"

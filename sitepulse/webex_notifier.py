"""Webex Teams REST API notifier for SitePulse."""

from dataclasses import dataclass
from datetime import datetime, timezone
import requests
from sitepulse.config import AppConfig
from sitepulse.geo_client import GeoLocation
from sitepulse.readiness import ReadinessAssessment
from sitepulse.weather_client import WeatherInfo

WEBEX_MESSAGES_URL = "https://webexapis.com/v1/messages"


@dataclass
class WebexResult:
    """Outcome of dispatching a SitePulse alert to Webex Teams."""

    mode: str
    sent: bool
    room_name: str
    markdown_message: str
    status_code: int
    message_id: str


def format_sitepulse_markdown(
    geo: GeoLocation,
    weather: WeatherInfo,
    readiness: ReadinessAssessment,
    engineer_name: str,
) -> str:
    """Build a structured Markdown summary for Webex Teams."""
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    badge = {
        "READY": "✅ READY",
        "CAUTION": "⚠️ CAUTION",
        "HOLD": "🛑 HOLD",
    }.get(readiness.status, readiness.status)

    return (
        f"### 🌐 SitePulse Environment Status — {badge} ({readiness.score}/100)\n"
        f"**Engineer:** {engineer_name} | **Target IP (IPv{geo.ip_version}):** `{geo.ip}`\n"
        f"**Location:** {geo.city}, {geo.region}, {geo.country} (`{geo.country_code}`) "
        f"| **Coords:** `{geo.latitude:.4f}, {geo.longitude:.4f}`\n"
        f"**Network / ISP:** {geo.isp} (AS{geo.asn}) | **Timezone:** `{geo.timezone}`\n"
        f"**Weather ({weather.provider}):** {weather.icon} {weather.condition} | "
        f"**Temp:** `{weather.temperature_c:.1f}°C` | **Humidity:** `{weather.humidity_pct}%` | "
        f"**Wind:** `{weather.wind_speed_kmh:.1f} km/h` | "
        f"**Precip:** `{weather.precipitation_mm:.1f} mm`\n"
        f"**Assessment:** {readiness.summary}\n"
        f"_Checked at {ts} via HTTPS REST APIs ({geo.provider} + {weather.provider})._"
    )


def send_webex_alert(
    cfg: AppConfig,
    geo: GeoLocation,
    weather: WeatherInfo,
    readiness: ReadinessAssessment,
    engineer_name: str,
    notify: bool = True,
) -> WebexResult:
    """Send live Webex Teams alert when enabled and configured, else simulate."""
    markdown_msg = format_sitepulse_markdown(geo, weather, readiness, engineer_name)

    if not notify:
        return WebexResult(
            mode="skipped",
            sent=False,
            room_name=cfg.webex_room_name,
            markdown_message=markdown_msg,
            status_code=0,
            message_id="not-sent",
        )

    if not cfg.has_webex_credentials:
        return WebexResult(
            mode="sim",
            sent=True,
            room_name=cfg.webex_room_name,
            markdown_message=markdown_msg,
            status_code=200,
            message_id="sim-sitepulse-001",
        )

    headers = {
        "Authorization": f"Bearer {cfg.webex_access_token}",
        "Content-Type": "application/json",
    }
    payload = {
        "roomId": cfg.webex_room_id,
        "markdown": markdown_msg,
    }
    resp = requests.post(
        WEBEX_MESSAGES_URL, json=payload, headers=headers, timeout=cfg.timeout_sec
    )
    if resp.status_code == 401:
        raise RuntimeError(
            "Webex API returned 401 Unauthorized — your 12-hour Webex access token "
            "expired. Refresh WEBEX_ACCESS_TOKEN in .env."
        )
    resp.raise_for_status()
    data = resp.json()

    return WebexResult(
        mode="live",
        sent=True,
        room_name=cfg.webex_room_name,
        markdown_message=markdown_msg,
        status_code=resp.status_code,
        message_id=data.get("id", "unknown"),
    )

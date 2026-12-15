"""End-to-end Multi-API orchestration workflow for SitePulse."""

from dataclasses import dataclass, field
import time
from sitepulse.config import AppConfig
from sitepulse.geo_client import GeoLocation, fetch_geolocation
from sitepulse.readiness import ReadinessAssessment, evaluate_site_readiness
from sitepulse.weather_client import WeatherInfo, fetch_weather
from sitepulse.webex_notifier import WebexResult, send_webex_alert


@dataclass
class SitePulseReport:
    """Complete Multi-API report returned to Web UI and CLI."""

    engineer_name: str
    geo: GeoLocation
    weather: WeatherInfo
    readiness: ReadinessAssessment
    webex: WebexResult
    geo_latency_ms: int
    weather_latency_ms: int
    total_latency_ms: int
    logs: list[str] = field(default_factory=list)


def run_site_check(
    ip_address: str,
    engineer_name: str = "Golpe",
    notify_webex: bool = True,
    cfg: AppConfig | None = None,
) -> SitePulseReport:
    """Execute Geo -> Weather -> Readiness -> Webex pipeline over HTTPS."""
    config = cfg or AppConfig.from_env()
    engineer = engineer_name.strip() or "Network Engineer"
    logs: list[str] = []
    t_start = time.perf_counter()

    # API 1: IP Geolocation over HTTPS
    t0 = time.perf_counter()
    geo = fetch_geolocation(ip_address, timeout=config.timeout_sec)
    geo_ms = int((time.perf_counter() - t0) * 1000)
    logs.append(
        f"[API 1/3] Geolocation resolved via {geo.provider} ({geo_ms} ms): "
        f"{geo.city}, {geo.country} ({geo.latitude:.4f}, {geo.longitude:.4f})"
    )

    # API 2: Open-Meteo Weather over HTTPS
    t1 = time.perf_counter()
    weather = fetch_weather(geo.latitude, geo.longitude, timeout=config.timeout_sec)
    weather_ms = int((time.perf_counter() - t1) * 1000)
    logs.append(
        f"[API 2/3] Weather fetched via {weather.provider} ({weather_ms} ms): "
        f"{weather.condition}, {weather.temperature_c:.1f}°C, "
        f"wind {weather.wind_speed_kmh:.1f} km/h"
    )

    # Readiness Evaluation
    readiness = evaluate_site_readiness(weather, config)
    logs.append(
        f"[Eval] Site Provisioning Readiness: {readiness.status} ({readiness.score}/100)"
    )

    # API 3: Webex Teams Alert over HTTPS
    webex = send_webex_alert(
        config, geo, weather, readiness, engineer, notify=notify_webex
    )
    if notify_webex:
        logs.append(
            f"[API 3/3] Webex alert ({webex.mode.upper()}) to '{webex.room_name}' "
            f"-> HTTP {webex.status_code} (id={webex.message_id})"
        )
    else:
        logs.append("[API 3/3] Webex alert skipped by user option.")

    total_ms = int((time.perf_counter() - t_start) * 1000)
    return SitePulseReport(
        engineer_name=engineer,
        geo=geo,
        weather=weather,
        readiness=readiness,
        webex=webex,
        geo_latency_ms=geo_ms,
        weather_latency_ms=weather_ms,
        total_latency_ms=total_ms,
        logs=logs,
    )

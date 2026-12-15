"""Site provisioning readiness evaluator combining environment & network context."""

from dataclasses import dataclass, field
from sitepulse.config import AppConfig
from sitepulse.weather_client import WeatherInfo

SEVERE_WMO_CODES = {65, 75, 82, 95, 96, 99}
MODERATE_WMO_CODES = {45, 48, 55, 63, 73, 81}


@dataclass
class ReadinessAssessment:
    """Provisioning safety decision for field/network engineers."""

    status: str  # "READY" | "CAUTION" | "HOLD"
    score: int   # 0-100
    summary: str
    checks: list[str] = field(default_factory=list)


def evaluate_site_readiness(
    weather: WeatherInfo, cfg: AppConfig
) -> ReadinessAssessment:
    """Evaluate whether environmental conditions are safe for site provisioning."""
    checks: list[str] = []
    score = 100
    hold_triggered = False
    caution_triggered = False

    if weather.weather_code in SEVERE_WMO_CODES:
        hold_triggered = True
        score -= 45
        checks.append(
            f"HOLD: Severe weather detected ({weather.condition}, WMO {weather.weather_code})."
        )
    elif weather.weather_code in MODERATE_WMO_CODES:
        caution_triggered = True
        score -= 20
        checks.append(
            f"CAUTION: Adverse weather ({weather.condition}, WMO {weather.weather_code})."
        )
    else:
        checks.append(f"PASS: Sky condition acceptable ({weather.condition}).")

    if weather.wind_speed_kmh > cfg.max_wind_kmh:
        hold_triggered = True
        score -= 30
        checks.append(
            f"HOLD: Wind {weather.wind_speed_kmh:.1f} km/h exceeds {cfg.max_wind_kmh:.1f} km/h."
        )
    elif weather.wind_speed_kmh > cfg.max_wind_kmh * 0.75:
        caution_triggered = True
        score -= 10
        checks.append(
            f"CAUTION: Elevated wind {weather.wind_speed_kmh:.1f} km/h."
        )
    else:
        checks.append(f"PASS: Wind speed normal ({weather.wind_speed_kmh:.1f} km/h).")

    if weather.precipitation_mm > cfg.max_precip_mm:
        hold_triggered = True
        score -= 25
        checks.append(
            f"HOLD: Precipitation {weather.precipitation_mm:.1f} mm exceeds "
            f"{cfg.max_precip_mm:.1f} mm."
        )
    elif weather.precipitation_mm > 0.0:
        caution_triggered = True
        score -= 10
        checks.append(
            f"CAUTION: Active precipitation ({weather.precipitation_mm:.1f} mm)."
        )
    else:
        checks.append("PASS: No active precipitation (0.0 mm).")

    if weather.temperature_c > cfg.max_temp_c or weather.temperature_c < cfg.min_temp_c:
        caution_triggered = True
        score -= 15
        checks.append(
            f"CAUTION: Temperature {weather.temperature_c:.1f}°C outside "
            f"{cfg.min_temp_c:.0f}–{cfg.max_temp_c:.0f}°C range."
        )
    else:
        checks.append(f"PASS: Temperature within operating range ({weather.temperature_c:.1f}°C).")

    score = max(0, min(100, score))
    if hold_triggered:
        status = "HOLD"
        summary = "Defer outdoor/tower hardware work; hazardous site environment."
    elif caution_triggered:
        status = "CAUTION"
        summary = "Proceed with caution; monitor local weather during provisioning."
    else:
        status = "READY"
        summary = "Environment clear — safe to proceed with site provisioning."

    return ReadinessAssessment(
        status=status,
        score=score,
        summary=summary,
        checks=checks,
    )

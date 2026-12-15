"""Configuration loader for SitePulse."""

from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()


@dataclass
class AppConfig:
    """Runtime settings for external REST APIs, thresholds, and Webex Teams."""

    webex_access_token: str = ""
    webex_room_id: str = ""
    webex_room_name: str = "SE Operations - L1 & L2 Support"
    timeout_sec: int = 10
    max_wind_kmh: float = 40.0
    max_precip_mm: float = 5.0
    max_temp_c: float = 38.0
    min_temp_c: float = 0.0

    @classmethod
    def from_env(cls) -> "AppConfig":
        """Load configuration from environment variables with safe defaults."""
        return cls(
            webex_access_token=os.getenv("WEBEX_ACCESS_TOKEN", "").strip(),
            webex_room_id=os.getenv("WEBEX_ROOM_ID", "").strip(),
            webex_room_name=os.getenv(
                "WEBEX_ROOM_NAME", "SE Operations - L1 & L2 Support"
            ).strip(),
            timeout_sec=int(os.getenv("SITEPULSE_TIMEOUT_SEC", "10")),
            max_wind_kmh=float(os.getenv("SITEPULSE_MAX_WIND_KMH", "40.0")),
            max_precip_mm=float(os.getenv("SITEPULSE_MAX_PRECIP_MM", "5.0")),
            max_temp_c=float(os.getenv("SITEPULSE_MAX_TEMP_C", "38.0")),
            min_temp_c=float(os.getenv("SITEPULSE_MIN_TEMP_C", "0.0")),
        )

    @property
    def has_webex_credentials(self) -> bool:
        """Return True if real Webex credentials are configured."""
        return bool(
            self.webex_access_token
            and self.webex_room_id
            and "your_webex" not in self.webex_access_token
            and "your_webex" not in self.webex_room_id
        )

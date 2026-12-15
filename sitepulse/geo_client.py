"""IP Geolocation REST API client over HTTPS (ipwho.is with ipapi.co fallback)."""

from dataclasses import dataclass
import ipaddress
import requests


@dataclass
class GeoLocation:
    """Normalized geolocation data parsed from external IP Geolocation JSON."""

    ip: str
    ip_version: int
    city: str
    region: str
    country: str
    country_code: str
    latitude: float
    longitude: float
    timezone: str
    isp: str
    asn: str
    provider: str
    raw_json: dict


def validate_public_ip(ip_str: str) -> str:
    """Validate that input is a syntactically valid, globally routable IPv4/IPv6 address."""
    cleaned = ip_str.strip()
    if not cleaned:
        raise ValueError("Target IP address cannot be empty.")
    try:
        addr = ipaddress.ip_address(cleaned)
    except ValueError as exc:
        raise ValueError(f"Invalid IPv4/IPv6 address: {cleaned!r}") from exc

    if addr.is_private or addr.is_loopback or addr.is_reserved or addr.is_multicast:
        raise ValueError(
            f"IP address {cleaned} is non-public ({addr.version and 'private/reserved'}); "
            "enter a public IPv4/IPv6 address (e.g., 8.8.8.8 or 2606:4700:4700::1111)."
        )
    return str(addr)


def fetch_geolocation(ip_str: str, timeout: int = 10) -> GeoLocation:
    """Fetch geolocation for a public IPv4/IPv6 address via HTTPS."""
    ip = validate_public_ip(ip_str)
    ip_version = ipaddress.ip_address(ip).version

    # Primary provider: ipwho.is (no API key required)
    primary_err: Exception | None = None
    try:
        resp = requests.get(f"https://ipwho.is/{ip}", timeout=timeout)
        resp.raise_for_status()
        data = resp.json()
        if data.get("success", True) and "latitude" in data and "longitude" in data:
            conn = data.get("connection") or {}
            tz = data.get("timezone") or {}
            return GeoLocation(
                ip=data.get("ip", ip),
                ip_version=ip_version,
                city=data.get("city") or "Unknown",
                region=data.get("region") or "Unknown",
                country=data.get("country") or "Unknown",
                country_code=data.get("country_code") or "--",
                latitude=float(data["latitude"]),
                longitude=float(data["longitude"]),
                timezone=tz.get("id") if isinstance(tz, dict) else str(tz or "UTC"),
                isp=conn.get("isp") or conn.get("org") or "Unknown ISP",
                asn=str(conn.get("asn") or "N/A"),
                provider="ipwho.is",
                raw_json=data,
            )
        primary_err = RuntimeError(data.get("message", "ipwho.is returned unsuccessful payload"))
    except Exception as exc:
        primary_err = exc

    # Fallback provider: ipapi.co
    try:
        resp = requests.get(
            f"https://ipapi.co/{ip}/json/",
            headers={"User-Agent": "SitePulse/1.0"},
            timeout=timeout,
        )
        resp.raise_for_status()
        data = resp.json()
        if data.get("error"):
            raise RuntimeError(data.get("reason", "ipapi.co error"))
        return GeoLocation(
            ip=data.get("ip", ip),
            ip_version=ip_version,
            city=data.get("city") or "Unknown",
            region=data.get("region") or "Unknown",
            country=data.get("country_name") or "Unknown",
            country_code=data.get("country_code") or "--",
            latitude=float(data["latitude"]),
            longitude=float(data["longitude"]),
            timezone=data.get("timezone") or "UTC",
            isp=data.get("org") or "Unknown ISP",
            asn=str(data.get("asn") or "N/A"),
            provider="ipapi.co",
            raw_json=data,
        )
    except Exception as fallback_err:
        raise RuntimeError(
            f"Geolocation lookup failed for {ip}. "
            f"Primary (ipwho.is): {primary_err}; Fallback (ipapi.co): {fallback_err}"
        ) from fallback_err

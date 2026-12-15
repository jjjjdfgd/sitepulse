"""Interactive CLI runner for SitePulse Multi-API Environment Status Dashboard."""

import argparse
import sys
from sitepulse.workflow import run_site_check


def main() -> int:
    parser = argparse.ArgumentParser(
        description="SitePulse: Multi-API Environment Status & Provisioning Readiness CLI"
    )
    parser.add_argument("--ip", default="8.8.8.8", help="Target public IPv4/IPv6 address")
    parser.add_argument("--engineer", default="Golpe", help="Engineer name for audit log")
    parser.add_argument(
        "--no-webex",
        action="store_true",
        help="Skip dispatching Webex Teams notification",
    )
    args = parser.parse_args()

    try:
        report = run_site_check(
            ip_address=args.ip,
            engineer_name=args.engineer,
            notify_webex=not args.no_webex,
        )
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    print("=" * 72)
    print(f"SitePulse Environment Status Report | Total Latency: {report.total_latency_ms} ms")
    print("=" * 72)
    print(f"Target IP   : {report.geo.ip} (IPv{report.geo.ip_version})")
    print(f"Location    : {report.geo.city}, {report.geo.region}, {report.geo.country}")
    print(f"Coordinates : {report.geo.latitude:.4f}, {report.geo.longitude:.4f}")
    print(f"Network/ISP : {report.geo.isp} (AS{report.geo.asn})")
    print("-" * 72)
    print(
        f"Weather     : {report.weather.condition} | "
        f"Temp: {report.weather.temperature_c:.1f} C | "
        f"Humidity: {report.weather.humidity_pct}% | "
        f"Wind: {report.weather.wind_speed_kmh:.1f} km/h | "
        f"Precip: {report.weather.precipitation_mm:.1f} mm"
    )
    print(f"Readiness   : {report.readiness.status} ({report.readiness.score}/100)")
    print(f"Summary     : {report.readiness.summary}")
    for chk in report.readiness.checks:
        print(f"  - {chk}")
    print("-" * 72)
    print(
        f"Webex Alert : mode={report.webex.mode.upper()} | sent={report.webex.sent} | "
        f"HTTP {report.webex.status_code} | id={report.webex.message_id}"
    )
    print("=" * 72)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

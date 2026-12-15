"""Flask Web Dashboard for SitePulse — Multi-API Environment Status Dashboard."""

import json
from flask import Flask, jsonify, render_template, request
from sitepulse.workflow import run_site_check

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index():
    ip_address = "8.8.8.8"
    engineer_name = "Suarez"
    notify_webex = True
    report = None
    geo_json_pretty = ""
    weather_json_pretty = ""
    error = None

    if request.method == "POST":
        ip_address = request.form.get("ip_address", "").strip()
        engineer_name = request.form.get("engineer_name", "Suarez").strip()
        notify_webex = request.form.get("notify_webex") == "on"
        try:
            report = run_site_check(
                ip_address=ip_address,
                engineer_name=engineer_name,
                notify_webex=notify_webex,
            )
            geo_json_pretty = json.dumps(report.geo.raw_json, indent=2)
            weather_json_pretty = json.dumps(report.weather.raw_json, indent=2)
        except Exception as exc:
            error = str(exc)

    return render_template(
        "index.html",
        ip_address=ip_address,
        engineer_name=engineer_name,
        notify_webex=notify_webex,
        report=report,
        geo_json_pretty=geo_json_pretty,
        weather_json_pretty=weather_json_pretty,
        error=error,
    )


@app.route("/api/check", methods=["POST"])
def api_check():
    """JSON REST endpoint for programmatic Multi-API site checks."""
    body = request.get_json(silent=True) or {}
    ip_address = str(body.get("ip_address", "")).strip()
    engineer_name = str(body.get("engineer_name", "API-Client")).strip()
    notify_webex = bool(body.get("notify_webex", False))

    try:
        report = run_site_check(
            ip_address=ip_address,
            engineer_name=engineer_name,
            notify_webex=notify_webex,
        )
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        return jsonify({"error": str(exc)}), 502

    return jsonify(
        {
            "ip": report.geo.ip,
            "location": {
                "city": report.geo.city,
                "region": report.geo.region,
                "country": report.geo.country,
                "latitude": report.geo.latitude,
                "longitude": report.geo.longitude,
                "isp": report.geo.isp,
            },
            "weather": {
                "condition": report.weather.condition,
                "temperature_c": report.weather.temperature_c,
                "humidity_pct": report.weather.humidity_pct,
                "wind_speed_kmh": report.weather.wind_speed_kmh,
                "precipitation_mm": report.weather.precipitation_mm,
            },
            "readiness": {
                "status": report.readiness.status,
                "score": report.readiness.score,
                "summary": report.readiness.summary,
            },
            "webex": {
                "mode": report.webex.mode,
                "sent": report.webex.sent,
                "status_code": report.webex.status_code,
                "message_id": report.webex.message_id,
            },
        }
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5055, debug=False)

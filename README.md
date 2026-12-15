# 🌐 SitePulse — Multi-API Environment Status Dashboard

**Course:** IT26210 — System Integration and Architecture (DEVASC Capstone)  
**Topic Proposal #6:** Multi-API Environment Status Dashboard  
**Team / Proponents:**
- **Talento** — Scrum Leader, DevOps & CI/CD Engineer (`Jenkinsfile`, GitHub Actions, Webex API)
- **Golpe** — Lead Python Developer & API Integration Architect (`geo_client.py`, `weather_client.py`, `readiness.py`, `workflow.py`)
- **Suarez** — Frontend & CLI Developer (`app.py`, `cli.py`, `templates/index.html`, `static/style.css`)
- **Lim, Phoenix** — QA Automation Engineer & Documentation Lead (`tests/`, Formal Documentation, Video Script)

---

## Overview
**SitePulse** is a Python web dashboard and CLI tool that integrates **three live HTTPS REST APIs** to give network and field engineers real-time environmental and network context before provisioning a physical site:

1. **IP Geolocation API (`https://ipwho.is/{ip}` with `https://ipapi.co/{ip}/json/` fallback):** Resolves any public IPv4/IPv6 address to city, region, country, latitude/longitude, ISP, ASN, and timezone.
2. **Open-Meteo Weather API (`https://api.open-meteo.com/v1/forecast`):** Fetches live temperature, apparent temperature, humidity, wind speed, precipitation, and WMO sky conditions for the site's exact coordinates.
3. **Cisco Webex Teams REST API (`https://webexapis.com/v1/messages`):** Dispatches formatted Markdown provisioning readiness alerts (`READY`, `CAUTION`, or `HOLD`) directly to the team's Webex Space.

---

## Quick Start

```powershell
# 1. Clone the repository
git clone https://github.com/jjjjdfgd/sitepulse.git
cd sitepulse

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment variables (optional for live Webex alerts)
copy .env.example .env
# Edit .env and set WEBEX_ACCESS_TOKEN and WEBEX_ROOM_ID

# 4. Run unit & integration tests
pytest -v

# 5. Run the CLI
python cli.py --ip 8.8.8.8 --engineer "Golpe"

# 6. Launch the Web Dashboard (http://127.0.0.1:5055)
python app.py
```

---

## CI/CD Pipeline
- **GitHub Actions (`.github/workflows/ci.yml`):** Automatically runs `compileall`, `flake8`, and `pytest -v` on every push and pull request to `main`.
- **Jenkins (`Jenkinsfile`):** Declarative multi-stage pipeline (`Checkout` → `Install Dependencies` → `Syntax & Lint Check` → `Unit & Integration Tests` with JUnit XML reporting).

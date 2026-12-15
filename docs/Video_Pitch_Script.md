# Video Pitch & Demonstration Script (Target: 7–8 Minutes)

> **Recording Tip:** Share screen at 1080p so code, JSON payloads, GitHub Actions, and Webex messages are crisp and legible. Have `python app.py` running at `http://127.0.0.1:5055` and your Webex Space open side-by-side.

---

## Segment 1: Introduction & Team Roles (~1 min)
- **Talento (Scrum Leader, DevOps & CI/CD):**
  > "Good day! We are presenting **SitePulse**, our Multi-API Environment Status Dashboard built for IT26210. Before network or field engineers deploy or provision hardware at a remote site, they need to know both where the target IP sits on the network and whether physical weather conditions at that site are safe. SitePulse solves this in one click using three live HTTPS REST APIs. I'm **Talento**, the Scrum Leader and DevOps/CI/CD Engineer."
- **Golpe:** "I'm **Golpe**, Lead Python Developer and API Integration Architect."
- **Suarez:** "I'm **Suarez**, Frontend and CLI Developer."
- **Lim, Phoenix:** "And I'm **Lim, Phoenix**, QA Automation Engineer and Documentation Lead."

---

## Segment 2: How the Project Was Made (~1.5 min)
- **Talento** *(screen share GitHub repo `jjjjdfgd/sitepulse` & `docs/Agile_Backlog_Kanban.md`)*:
  > "We followed an Agile Scrum workflow with daily stand-ups in our Webex Teams space. Here is our public GitHub repository and Sprint Kanban board (`SP-101` through `SP-110`), where every feature was tracked by module owner, pushed to `main` using a trunk-based workflow, linted with `flake8`, and verified automatically by our `pytest` CI pipeline."

---

## Segment 3: Implementation Breakdown (~2.5 min)
- **Golpe** *(show `sitepulse/geo_client.py` & `sitepulse/readiness.py`)*:
  > "I built the core Python API pipeline. First, `validate_public_ip` uses Python's `ipaddress` module to reject private or malformed IPs. Then `fetch_geolocation` queries `ipwho.is` over HTTPS with an automatic fallback to `ipapi.co`. Using the returned latitude and longitude, `fetch_weather` queries Open-Meteo over HTTPS and `evaluate_site_readiness` scores wind, precipitation, temperature, and WMO weather codes into `READY`, `CAUTION`, or `HOLD`."
- **Suarez** *(show `app.py` & `templates/index.html`)*:
  > "I built the Flask web dashboard on port 5055, the `/api/check` REST endpoint, and the CLI (`cli.py`). The UI includes quick-test IPv4/IPv6 presets, real-time toast notifications so engineers know when HTTPS queries are in flight, and a live raw JSON viewer."
- **Talento** *(show `.github/workflows/ci.yml`, `Jenkinsfile`, & `sitepulse/webex_notifier.py`)*:
  > "I implemented our Webex Teams notifier posting Markdown cards to `webexapis.com/v1/messages`, and set up our dual CI/CD pipeline using both a declarative `Jenkinsfile` and GitHub Actions."
- **Lim, Phoenix** *(show `tests/test_geo_client.py` & `pytest -v` output)*:
  > "I wrote our 15-test `pytest` suite covering IP validation, API fallback behavior, weather parsing, readiness thresholds, and Flask routes. One technical obstacle we solved was a `@patch` collision in `test_workflow.py` where two decorators patched `requests.get` simultaneously—we resolved it using a single `side_effect` list."

---

## Segment 4: Live Project Demonstration (~2.5–3 min)
1. **Suarez** opens `http://127.0.0.1:5055`, clicks **`8.8.8.8 (US)`** (or **`208.67.222.222`**), keeps **"Send live status alert to Webex Teams Space"** checked, and clicks **Run Multi-API Site Check**.
2. Point out:
   - The blue loading toast followed by the green **`✅ SitePulse Check Complete`** toast.
   - The **Readiness Banner** (`READY` / `CAUTION` / `HOLD`), **Geolocation Card**, **Live Weather Card**, and **Live Parsed JSON Payloads**.
3. Switch to **Webex Teams** (`SE Operations - L1 & L2 Support`) and show the newly arrived **SitePulse Environment Status** card.
4. Switch to **GitHub → Actions** tab and show the **green passing `SitePulse CI` workflow run** (`compileall`, `flake8`, `15 passed`).
5. **Talento** wraps up: "Thank you for watching our presentation on SitePulse!"

# IT26210 — System Integration and Architecture
## Final Capstone Project Documentation: **SitePulse** (Multi-API Environment Status Dashboard)

- **Course:** IT26210 — System Integration and Architecture (DEVASC)
- **Project Topic:** Topic Proposal #6 — Multi-API Environment Status Dashboard
- **Public GitHub Repository:** `https://github.com/jjjjdfgd/sitepulse`
- **Date:** December 15, 2026
- **Proponents:**
  - **Talento** — Scrum Leader, DevOps & CI/CD Engineer
  - **Golpe** — Lead Python Developer & API Integration Architect
  - **Suarez** — Frontend & CLI Developer
  - **Lim, Phoenix** — QA Automation Engineer & Documentation Lead

---

## 1. Objectives

### General Objective
To design, implement, test, and deploy **SitePulse**, a Python-based Multi-API Environment Status Dashboard that integrates IP geolocation, live meteorological data, and Cisco Webex Teams messaging over HTTPS to provide network and field engineers with real-time environmental context prior to site provisioning.

### Specific Objectives
1. **Input Validation & IP Geolocation Integration:** To validate public IPv4/IPv6 addresses using Python's `ipaddress` module and securely parse JSON geolocation metadata (city, region, country, coordinates, ISP, ASN) from `ipwho.is` (with automatic `ipapi.co` fallback) over HTTPS.
2. **Meteorological REST API Integration:** To retrieve real-time weather conditions (temperature, humidity, wind speed, precipitation, and WMO weather codes) from the Open-Meteo REST API using resolved site coordinates.
3. **Automated Provisioning Readiness Evaluation:** To implement a threshold-based scoring engine (`READY`, `CAUTION`, `HOLD`) that translates raw environmental metrics into actionable engineering safety decisions.
4. **ChatOps Notification & Dual Interface:** To deliver both a responsive Flask Web Dashboard (with raw JSON inspection and toast notifications) and an interactive CLI that automatically dispatch formatted Markdown alerts to Cisco Webex Teams.
5. **Automated Testing & CI/CD Pipeline:** To achieve comprehensive unit and integration test coverage using `pytest` with `unittest.mock`, enforced automatically via a declarative `Jenkinsfile` and GitHub Actions (`ci.yml`).

---

## 2. Scopes and Limitations

### Scope
- **APIs Integrated:** Three live HTTPS REST APIs: `ipwho.is` (primary IP geolocation) with `ipapi.co` fallback, `api.open-meteo.com` (live weather forecast), and `webexapis.com/v1/messages` (Cisco Webex Teams notifications).
- **Target Inputs & Outputs:** Supports public IPv4 and IPv6 addresses; outputs normalized geolocation, live weather telemetry, a 0–100 provisioning readiness score, raw JSON payloads, and Webex Markdown cards.
- **User Interfaces:** Both a Graphical Web User Interface (Flask + HTML/CSS/JavaScript on port `5055` plus a `/api/check` JSON endpoint) and a Command-Line Interface (`cli.py`).
- **Methodology & Tooling:** Developed using Agile Scrum (daily stand-ups, sprint backlog, Kanban tracking), GitHub version control, `pytest` + `flake8`, and CI/CD (`Jenkinsfile` + GitHub Actions).

### Limitations
- **Public IP Requirement:** Private, loopback, multicast, and reserved IP ranges (RFC 1918 / RFC 4193) are intentionally rejected because external geolocation APIs only resolve publicly routable addresses.
- **Third-Party Rate Limits & Token Expiry:** Free-tier public APIs (`ipwho.is`, `ipapi.co`, `open-meteo.com`) enforce per-minute/daily rate limits, and personal Webex Developer tokens expire every 12 hours unless replaced with a persistent Webex Bot token.
- **Lab-Grade Security Scope:** Configuration secrets are stored in a local `.env` file (excluded via `.gitignore`); enterprise production deployment would require a secrets vault (e.g., HashiCorp Vault or AWS Secrets Manager), HTTPS reverse proxy termination, and role-based access control (RBAC).
- **Weather-Only Physical Context:** SitePulse evaluates environmental readiness from meteorological and IP location data and does not directly query on-premises router telemetry via NETCONF/SNMP.

---

## 3. Related Literatures

1. **Cisco Networking Academy.** (2020). *DevNet Associate (DEVASC) v1.0: Network Programmability and Automation*. Cisco Systems, Inc.
2. **Fielding, R. T., & Reschke, J.** (2014). *Hypertext Transfer Protocol (HTTP/1.1): Semantics and Content (RFC 7231)*. Internet Engineering Task Force (IETF). https://datatracker.ietf.org/doc/html/rfc7231
3. **Bray, T.** (2017). *The JavaScript Object Notation (JSON) Data Interchange Format (RFC 8259)*. Internet Engineering Task Force (IETF). https://datatracker.ietf.org/doc/html/rfc8259
4. **Rescorla, E.** (2018). *The Transport Layer Security (TLS) Protocol Version 1.3 (RFC 8446)*. Internet Engineering Task Force (IETF). https://datatracker.ietf.org/doc/html/rfc8446
5. **Kreutz, D., Ramos, F. M. V., Verissimo, P. E., Rothenberg, C. E., Azodolmolky, S., & Uhlig, S.** (2015). Software-Defined Networking: A comprehensive survey. *Proceedings of the IEEE*, 103(1), 14–76. https://doi.org/10.1109/JPROC.2014.2371999
6. **Nunes, B. A. A., Mendonca, M., Nguyen, X.-N., Obraczka, K., & Turletti, T.** (2014). A survey of Software-Defined Networking: Past, present, and future of programmable networks. *IEEE Communications Surveys & Tutorials*, 16(3), 1617–1634.
7. **Cisco Systems.** (2025). *Webex Messaging REST API Reference: Create a Message (`/v1/messages`)*. Cisco Webex for Developers. https://developer.webex.com/docs/api/v1/messages/create-a-message
8. **Open-Meteo.** (2025). *Open-Meteo Free Weather Forecast API Documentation & WMO Weather Interpretation Codes*. https://open-meteo.com/en/docs
9. **ipwho.is.** (2025). *IP Geolocation JSON API Documentation*. https://ipwho.is/documentation
10. **ipapi.** (2025). *ipapi.co IP Address Location REST API Reference*. https://ipapi.co/api/
11. **Pallets Projects.** (2024). *Flask Web Development Microframework Documentation (v3.x)*. https://flask.palletsprojects.com/
12. **Reitz, K.** (2024). *Requests: HTTP for Humans — Python Library Documentation*. Python Software Foundation. https://requests.readthedocs.io/
13. **Krekel, H., et al.** (2024). *pytest: Helps you write better programs — Python Testing Framework*. https://docs.pytest.org/
14. **CloudBees / Jenkins Project.** (2024). *Jenkins User Documentation: Declarative Pipeline Syntax (`Jenkinsfile`)*. https://www.jenkins.io/doc/book/pipeline/syntax/
15. **GitHub, Inc.** (2025). *GitHub Actions Documentation: Automating Software Workflows with CI/CD*. https://docs.github.com/en/actions
16. **Schwaber, K., & Sutherland, J.** (2020). *The Scrum Guide: The Definitive Guide to Scrum*. Scrum.org. https://scrumguides.org/

---

## 4. Implementation

### Team Dynamics & Agile Process
The team adopted an **Agile Scrum** workflow structured around short iterative sprints tracked in `docs/Agile_Backlog_Kanban.md`:
- **Scrum Leader (Talento):** Facilitated daily 15-minute stand-ups in Cisco Webex Teams, managed sprint priorities, and maintained CI/CD pipelines.
- **Recorder & Documentation Lead (Lim, Phoenix):** Documented sprint progress, test coverage results, and compiled formal project documentation.
- **Lead Python Developer (Golpe):** Architected the core HTTPS REST clients, validation logic, and readiness scoring engine.
- **Frontend & CLI Developer (Suarez):** Built the Flask dashboard, interactive CLI, `/api/check` endpoint, and toast feedback UX.

### System Architecture / Design
SitePulse follows a modular, layered architecture:
1. **Presentation Layer (`app.py`, `templates/index.html`, `cli.py`):** Captures the target IPv4/IPv6 address and engineer name, renders parsed results, raw JSON payloads, and real-time toast indicators.
2. **Orchestration Layer (`sitepulse/workflow.py`):** Executes the timed pipeline (`Geo -> Weather -> Readiness -> Webex`) and records per-API latency.
3. **Integration Layer (`geo_client.py`, `weather_client.py`, `webex_notifier.py`):** Performs TLS-encrypted HTTPS `GET`/`POST` requests using `requests` with explicit timeouts and structured error handling.
4. **Domain Logic (`sitepulse/readiness.py`):** Evaluates WMO weather codes, wind speed, precipitation, and ambient temperature against configurable thresholds in `AppConfig`.

### Development & Version Control
All code was managed in the public GitHub repository (`https://github.com/jjjjdfgd/sitepulse`) using a streamlined trunk-based workflow on `main`, with `.gitignore` protecting `.env` credentials and each team member owning dedicated modules tracked in the Agile Sprint Backlog. When test decorator collisions occurred in `tests/test_workflow.py` (where two `@patch` decorators targeted `requests.get`), the team resolved the conflict by consolidating into a single ordered `side_effect` mock list.

### Testing & CI/CD
- **Test Plan (`tests/`):** 15 automated unit and integration tests using `pytest` and `unittest.mock` cover IPv4/IPv6 validation, private-IP rejection, `ipwho.is` + `ipapi.co` fallback, Open-Meteo JSON parsing, `READY`/`CAUTION`/`HOLD` scoring, Webex Bearer token headers, and Flask routes (`/`, `/api/check`).
- **Automated CI/CD:** Every push and pull request triggers `.github/workflows/ci.yml` on `ubuntu-latest` (running `compileall`, `flake8 --max-line-length=100`, and `pytest -v`), complemented by a declarative `Jenkinsfile` for Jenkins environments.

---

## 5. Conclusion with Recommendation

### Conclusion
SitePulse successfully met all general and specific objectives. By chaining three live HTTPS REST APIs (`ipwho.is`/`ipapi.co`, `open-meteo.com`, and `webexapis.com`) behind strict IP validation and automated readiness scoring, the team delivered a reliable, zero-simulation dashboard that gives network engineers immediate situational awareness before dispatching field crews. Major technical obstacles—including `requests.get` mock collisions and 12-hour Webex token expiration handling—were resolved through clean test design and explicit HTTP 401 diagnostics.

### Recommendations
1. **Persistent Webex Bot Account:** Migrate from a 12-hour personal developer token to a dedicated Webex Bot token for uninterrupted 24/7 alerting.
2. **Historical Telemetry & Caching:** Add SQLite/PostgreSQL logging and short-TTL caching to reduce redundant API calls and track site weather trends over time.
3. **Multi-Site Batch Scanning & Authentication:** Extend `/api/check` to accept CSV/JSON lists of branch gateway IPs and add OAuth2/SSO authentication for enterprise deployment.

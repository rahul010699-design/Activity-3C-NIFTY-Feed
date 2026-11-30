# NIFTY Option Feed on GCP

## 1. Project Overview

This project implements a mock-mode NIFTY options feed and alerting system. It generates synthetic NIFTY market snapshots, evaluates option-chain metrics, and records alerts.

The application is containerized using Docker and Docker Compose.

**Current status:** Local Docker implementation completed and tested. GCP deployment is pending due to a billing account restriction.

## 2. Architecture

The local application consists of:

- **Feed Service:** Generates mock NIFTY option-chain snapshots.
- **Alerter Service:** Evaluates PCR and India VIX thresholds.
- **Snapshot Storage:** Persists the latest snapshot.
- **Alert Storage:** Records triggered alerts.
- **Docker Compose:** Runs both services locally.

See [Architecture Documentation](docs/architecture.md) for the local and planned GCP architecture diagrams.

## 3. Technology Stack

- Python
- Docker
- Docker Compose
- JSON
- Google Cloud Platform (target deployment)

## 4. Project Structure

```text
Activity-3C-NIFTY-Feed/
├── feed/
│   ├── main.py
│   ├── Dockerfile
│   └── __init__.py
├── alerter/
│   ├── main.py
│   └── Dockerfile
├── docs/
│   ├── architecture.md
│   ├── runbook.md
│   ├── incident-note.md
│   ├── gcp-cheatsheet.md
│   └── evidence/
├── docker-compose.yml
├── .gitignore
└── README.md
```

## 5. Prerequisites

- Windows, Linux, or macOS
- Docker Desktop or Docker Engine
- Docker Compose

Python installation is not required to run the containerized application.

## 6. Run Locally

Clone the repository:

```bash
git clone https://github.com/rahul010699-design/Activity-3C-NIFTY-Feed.git
cd Activity-3C-NIFTY-Feed
```

Build and start both services:

```bash
docker compose up --build -d
```

Check running containers:

```bash
docker compose ps
```

## 7. Health Checks

Feed service:

```powershell
Invoke-RestMethod http://localhost:8000/health
```

Alerter service:

```powershell
Invoke-RestMethod http://localhost:8001/health
```

Both services should return a healthy status.

## 8. Collect a Mock Snapshot

```powershell
Invoke-RestMethod -Method Post -Uri "http://localhost:8000/collect"
```

The feed generates a synthetic NIFTY snapshot and sends a snapshot-ready notification to the alerter.

## 9. View Latest Snapshot

```powershell
Invoke-RestMethod http://localhost:8000/latest
```

## 10. View Application Logs

View logs from both services:

```bash
docker compose logs -f
```

View only feed logs:

```bash
docker compose logs -f feed
```

View only alerter logs:

```bash
docker compose logs -f alerter
```

## 11. Stored Data

The application uses the shared local `data/` directory to store:

- `latest_snapshot.json`
- `previous_snapshot.json`
- `alerts.log`

The `data/` directory is excluded from Git using `.gitignore`.

## 12. Alert Conditions

The alerter evaluates the following conditions:

| Alert | Condition |
|---|---|
| PCR_LOW | PCR below 0.70 |
| PCR_HIGH | PCR above 1.30 |
| VIX_JUMP | India VIX increase above 10% |

Triggered alerts are recorded in `data/alerts.log`.

## 13. Local Integration Test Results

The application was tested locally using Docker Compose.

### Verified Services

- NIFTY Feed: Healthy on port 8000.
- NIFTY Alerter: Healthy on port 8001.
- Feed-to-alerter notification: Successful.
- Snapshot persistence: Verified.
- Alert persistence: Verified.
- Asia/Kolkata timestamps: Verified (+05:30).

### Alert Testing

The following alert conditions were tested:

- PCR_LOW
- PCR_HIGH
- VIX_JUMP

Final configured thresholds:

- `PCR_LOW = 0.70`
- `PCR_HIGH = 1.30`
- `VIX_JUMP_PCT = 10.0`

## 14. Evidence Screenshots

The following screenshots document the local implementation and testing:

1. [Docker containers](docs/evidence/01-docker-containers.png)
2. [Feed health check](docs/evidence/02-feed-health.png)
3. [Alerter health check](docs/evidence/03-alerter-health.png)
4. [Mock snapshot](docs/evidence/04-mock-snapshot.png)
5. [VIX alert](docs/evidence/05-vix-alert.png)
6. [Alert logs](docs/evidence/06-alert-logs.png)
7. [GitHub repository](docs/evidence/07-github-repository.png)

These are local testing screenshots, not GCP deployment evidence.

## 15. Documentation

- [Architecture Documentation](docs/architecture.md)
- [Operational Runbook](docs/runbook.md)
- [Incident Note](docs/incident-note.md)
- [GCP BigQuery and Cloud Scheduler Cheat Sheet](docs/gcp-cheatsheet.md)

## 16. Stop Services

Stop and remove the local containers:

```bash
docker compose down
```

## 17. Security and Important Notes

- This implementation uses synthetic mock data.
- It does not connect to a broker or perform real trades.
- It does not scrape NSE websites.
- No API keys or credentials are stored in the source code.
- Broker credentials should be stored in Secret Manager when live mode is configured.
- The intended Cloud Run services should remain private and use authenticated invocation.

## 18. Planned GCP Deployment

The intended assignment architecture includes:

- Cloud Run
- Cloud Scheduler
- Cloud Storage
- BigQuery
- Pub/Sub
- Secret Manager
- Cloud Monitoring
- Artifact Registry

**Deployment status:** GCP deployment has not been completed because the project's billing account is restricted due to a delinquent state.

Cloud Run, Cloud Scheduler, Cloud Storage, BigQuery, Pub/Sub, and Cloud Monitoring remain pending. The local Docker implementation is verified, but cloud deployment and cloud-side validation are not claimed as completed.

---

**Repository:** https://github.com/rahul010699-design/Activity-3C-NIFTY-Feed

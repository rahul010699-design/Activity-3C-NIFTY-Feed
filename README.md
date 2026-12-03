# NIFTY Option Feed on GCP

## 1. Project Overview

This project implements a mock-mode NIFTY options feed and alerting system. It generates synthetic NIFTY market snapshots, evaluates option-chain metrics, and records alerts.

The application is containerized using Docker and Docker Compose.

**Current status:** Local Docker implementation completed and tested. Partial GCP setup completed, including BigQuery dataset and tables with mock records, four service accounts, and the Pub/Sub topic. Full deployment remains blocked by the project's billing restriction.

## 2. Architecture

The local application consists of:

- **Feed Service:** Generates mock NIFTY option-chain snapshots.
- **Alerter Service:** Evaluates PCR and India VIX thresholds.
- **Snapshot Storage:** Persists the latest snapshot.
- **Snapshot Archive:** Stores timestamped JSON snapshots locally and removes snapshots older than 30 days.
- **Alert Storage:** Records triggered alerts.
- **Docker Compose:** Runs both services locally.

The local feed sends HTTP notifications to the alerter to simulate push-based event delivery. This is not an actual GCP Pub/Sub push subscription.

## 3. Technology Stack

- Python
- Docker
- Docker Compose
- JSON
- Google Cloud Platform (target deployment)
- BigQuery (partial GCP setup)
- Pub/Sub (topic created; push subscription pending)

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
├── scripts/
│   └── collect.ps1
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

The local scheduled collection script writes its execution log to `scripts/collection.log`. Runtime logs are excluded from Git.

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

The feed generates a synthetic NIFTY snapshot, saves it locally, and sends a snapshot-ready HTTP notification to the alerter.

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
- `raw_snapshots/` — timestamped JSON snapshot archive with 30-day local retention.

The `data/` directory is excluded from Git using `.gitignore`.

The local archive retention implementation is independent of Google Cloud Storage. A GCP bucket and its lifecycle policy have not yet been configured.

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
- Feed-to-alerter HTTP notification: Successful.
- Snapshot persistence: Verified.
- Timestamped JSON archive: Verified.
- Local 30-day retention cleanup: Implemented and tested.
- Alert persistence: Verified.
- Asia/Kolkata timestamps: Verified (+05:30).
- Local scheduled collection: Verified using Windows Task Scheduler with a five-minute repetition interval.

### Alert Testing

The following alert conditions were tested:

- PCR_LOW
- PCR_HIGH
- VIX_JUMP

Final configured thresholds:

- `PCR_LOW = 0.70`
- `PCR_HIGH = 1.30`
- `VIX_JUMP_PCT = 10.0`

The feed-to-alerter notification was tested through local HTTP delivery. This validates the local notification workflow, not a real GCP Pub/Sub push subscription.

## 14. Evidence Screenshots

The following screenshots document the local implementation, GCP resources, and billing-related deployment limitations:

1. [Docker containers](docs/evidence/01-docker-containers.png)
2. [Feed health check](docs/evidence/02-feed-health.png)
3. [Alerter health check](docs/evidence/03-alerter-health.png)
4. [Mock snapshot](docs/evidence/04-mock-snapshot.png)
5. [VIX alert](docs/evidence/05-vix-alert.png)
6. [Alert logs](docs/evidence/06-alert-logs.png)
7. [GitHub repository](docs/evidence/07-github-repository.png)
8. [Scheduled collection trigger](docs/evidence/08-scheduled-collection-trigger.png)
9. [Automatic collection log](docs/evidence/09-automatic-collection-log.png)
10. [JSON snapshot archive](docs/evidence/10-json-snapshot-archive.png)
11. [Snapshot JSON content](docs/evidence/11-snapshot-json-content.png)
12. [Retention cleanup](docs/evidence/12-retention-cleanup.png)
13. [BigQuery dataset and tables](docs/evidence/13-bigquery-dataset-tables.png)
14. [BigQuery option snapshots](docs/evidence/14-bigquery-option-snapshots.png)
15. [BigQuery chain metrics](docs/evidence/15-bigquery-chain-metrics.png)
16. [GCP service accounts](docs/evidence/16-gcp-service-accounts.png)
17. [Pub/Sub topic](docs/evidence/17-pubsub-topic.png)
18. [Pub/Sub publisher IAM](docs/evidence/18-pubsub-publisher-iam.png)
19. [BigQuery dataset IAM](docs/evidence/19-bigquery-dataset-iam.png)
20. [BigQuery Job User IAM](docs/evidence/20-bigquery-jobuser-iam.png)
21. [Cloud Run deployment status](docs/evidence/21-cloud-run-deployment-status.png)
22. [Artifact Registry billing restriction](docs/evidence/22-artifact-registry-billing-block.png)
23. [Cloud Storage bucket status](docs/evidence/23-cloud-storage-bucket-status.png)
24. [Pub/Sub subscription status](docs/evidence/24-pubsub-subscription-status.png)
25. [Cloud Scheduler billing restriction](docs/evidence/25-cloud-scheduler-billing-block.png)
26. [Cloud Monitoring policy status](docs/evidence/26-cloud-monitoring-policy-status.png)

These screenshots document local testing and the actual GCP resource status. They do not represent a completed GCP deployment.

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

## 18. GCP Deployment Progress

The project has partial GCP resources configured in project `devops-activity-3b`, region `asia-south1`.

### Completed GCP Resources

| Component | Status | Details |
|---|---|---|
| BigQuery dataset | Created | `nifty_feed` |
| BigQuery table | Created and loaded | `option_snapshots` — 4 illustrative mock rows |
| BigQuery table | Created and loaded | `chain_metrics` — 1 illustrative mock row |
| Service accounts | Created | Four dedicated service accounts |
| BigQuery dataset IAM | Configured | `sa-feed-runtime` granted BigQuery Data Editor |
| BigQuery project IAM | Configured | `sa-feed-runtime` granted BigQuery Job User |
| Pub/Sub topic | Created | `nifty-snapshots` |
| Pub/Sub topic IAM | Configured | `sa-feed-runtime` granted Pub/Sub Publisher |

The BigQuery records were loaded manually from local CSV files. They are illustrative mock data and are not automatically streamed from the feed service.

### Local Implementation Verified

- Docker images built successfully for both services.
- Feed and alerter containers tested locally.
- Mock snapshot generation and persistence verified.
- Feed-to-alerter HTTP notification verified through local push simulation.
- Local five-minute scheduled collection verified.
- Local timestamped JSON archival and 30-day retention cleanup implemented and tested.
- PCR and India VIX alert conditions tested.

### Pending or Blocked GCP Resources

| Component | Status | Reason |
|---|---|---|
| Cloud Storage bucket | Blocked | Billing restriction |
| Artifact Registry | Blocked | `403 BILLING_DISABLED` |
| Cloud Run feed and alerter | Not deployed | Billing restriction |
| Cloud Scheduler | Blocked | Billing restriction |
| Pub/Sub push subscription | Not configured | Alerter endpoint not deployed |
| Secret Manager | Not configured | Deployment pending |
| Cloud Monitoring alerts | Not configured | Cloud deployment pending |

### Deployment Limitation

Full GCP deployment is currently blocked because the project's billing account is in a delinquent state. The Artifact Registry API returned `403 BILLING_DISABLED`.

The BigQuery dataset, tables, manually loaded mock records, service accounts, and Pub/Sub topic have been created successfully. However, these resources do not represent a fully deployed or automated cloud pipeline.

The local Docker implementation is verified independently. No live market data, broker integration, or production cloud deployment is claimed.

---
# NIFTY Option Feed - Operations Runbook

## 1. Purpose

This runbook explains how to operate, validate and troubleshoot the local mock-mode NIFTY feed and alerting application.

## 2. Prerequisites

- Windows 11
- Docker Desktop
- Docker Compose
- Git
- PowerShell

## 3. Start the Application

Open PowerShell in the project root directory.

Build and start both services:

```powershell
docker compose up --build -d
```

Check container status:

```powershell
docker compose ps
```

Both `nifty-feed` and `nifty-alerter` should be running.

## 4. Health Checks

Feed service:

```powershell
Invoke-RestMethod http://localhost:8000/health
```

Alerter service:

```powershell
Invoke-RestMethod http://localhost:8001/health
```

Both services should return a healthy status.

## 5. Collect a Mock Snapshot

Execute:

```powershell
Invoke-RestMethod -Method Post -Uri "http://localhost:8000/collect"
```

The feed generates a synthetic NIFTY snapshot, persists it locally and sends a notification to the alerter.

## 6. Verify the Latest Snapshot

Execute:

```powershell
Invoke-RestMethod http://localhost:8000/latest
```

Check the timestamp, NIFTY price, India VIX, PCR and option-chain records.

## 7. Verify Snapshot Archive and Retention

Snapshots are stored locally in:

```text
data/raw_snapshots/
```

The application retains snapshots for 30 days and removes older archived JSON files during collection.

List archived snapshots:

```powershell
Get-ChildItem .\data\raw_snapshots\
```

Check whether an old test snapshot has been removed:

```powershell
Test-Path .\data\raw_snapshots\old_test_snapshot.json
```

Expected result after successful cleanup:

```text
False
```

**Note:** This is local filesystem retention. It is not a deployed Cloud Storage lifecycle policy.

## 8. Verify Alerts

Inspect the alert log:

```powershell
Get-Content .\data\alerts.log
```

The alerter checks:

| Alert | Condition |
|---|---|
| PCR_LOW | PCR below 0.70 |
| PCR_HIGH | PCR above 1.30 |
| VIX_JUMP | India VIX increase above 10% |

Triggered alerts are recorded in `data/alerts.log`.

## 9. Local Scheduled Collection

A Windows Task Scheduler task named `NIFTY-Feed-Collection` runs the collection script every five minutes.

Script location:

```text
scripts/collect.ps1
```

Check the collection log:

```powershell
Get-Content .\scripts\collection.log -Tail 20
```

Successful executions are recorded with the `SUCCESS` status.

**Note:** This is Windows Task Scheduler, not GCP Cloud Scheduler.

## 10. View Application Logs

View both services:

```powershell
docker compose logs -f
```

Feed service:

```powershell
docker compose logs -f feed
```

Alerter service:

```powershell
docker compose logs -f alerter
```

## 11. Troubleshooting

### Containers are not running

```powershell
docker compose ps
docker compose logs
```

### Feed service is unavailable

```powershell
docker compose logs feed
```

### Alerter service is unavailable

```powershell
docker compose logs alerter
```

### Rebuild the application

```powershell
docker compose down
docker compose up --build -d
```

## 12. Stop the Application

```powershell
docker compose down
```

## 13. Operational and Security Notes

- The application currently uses synthetic mock data.
- No broker credentials are required in mock mode.
- No real trades are executed.
- No NSE website scraping is performed.
- Generated snapshots and alerts are stored in the local `data/` directory.
- The local archive implements 30-day retention.
- No API keys or credentials should be committed to GitHub.
- The intended Cloud Run services should remain private and use authenticated invocation.

## 14. GCP Deployment Status

The following GCP resources have been created:

- BigQuery dataset `nifty_feed`.
- BigQuery tables `option_snapshots` and `chain_metrics`.
- Four dedicated service accounts.
- Pub/Sub topic `nifty-snapshots`.
- BigQuery dataset-level access for `sa-feed-runtime`.
- BigQuery Job User permission for `sa-feed-runtime`.
- Pub/Sub Publisher permission for `sa-feed-runtime`.

The BigQuery tables contain manually loaded illustrative mock records, not automatically streamed feed data.

The following deployment components remain pending:

- Cloud Storage bucket and lifecycle policy.
- Artifact Registry repository.
- Private Cloud Run feed and alerter services.
- Pub/Sub push subscription.
- GCP Cloud Scheduler job.
- Secret Manager configuration.
- Cloud Monitoring alert policies and email notifications.

Cloud deployment is blocked by the project's billing restriction. Artifact Registry and Cloud Scheduler requests returned billing-related errors.

Local Docker testing is complete, but the end-to-end GCP pipeline has not been deployed.

## 15. References

- [GitHub Repository](https://github.com/rahul010699-design/Activity-3C-NIFTY-Feed)
- [Architecture Documentation](architecture.md)
- [Incident Note](incident-note.md)
- [GCP Cheat Sheet](gcp-cheatsheet.md)

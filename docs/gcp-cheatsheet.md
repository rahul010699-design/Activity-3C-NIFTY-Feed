
# GCP Cheat Sheet - Activity 3C

**Project ID:** `devops-activity-3b`  
**Region:** `asia-south1`  
**Data mode:** `MOCK`

This document records the GCP configuration, completed resources, validation commands and pending deployment tasks for the NIFTY Options Feed assignment.

## 1. Project Configuration

Set the active GCP project and region:

```powershell
gcloud config set project devops-activity-3b
gcloud config set compute/region asia-south1
```

Verify configuration:

```powershell
gcloud config get-value project
gcloud config get-value compute/region
```

## 2. BigQuery Configuration

**Dataset:** `nifty_feed`  
**Location:** `asia-south1`

### Table: option_snapshots

| Column | Type |
|---|---|
| timestamp | TIMESTAMP |
| symbol | STRING |
| expiry_date | DATE |
| strike_price | FLOAT64 |
| option_type | STRING |
| open_interest | INT64 |
| volume | INT64 |
| ltp | FLOAT64 |
| underlying_price | FLOAT64 |
| data_mode | STRING |

### Table: chain_metrics

| Column | Type |
|---|---|
| timestamp | TIMESTAMP |
| symbol | STRING |
| underlying_price | FLOAT64 |
| india_vix | FLOAT64 |
| pcr | FLOAT64 |
| total_call_oi | INT64 |
| total_put_oi | INT64 |
| market_open | BOOL |
| data_mode | STRING |

### Verify BigQuery records

```powershell
bq query --use_legacy_sql=false 'SELECT COUNT(*) AS total_rows FROM `devops-activity-3b.nifty_feed.option_snapshots`'

bq query --use_legacy_sql=false 'SELECT COUNT(*) AS total_rows FROM `devops-activity-3b.nifty_feed.chain_metrics`'
```

**Last verified sample counts:**
- `option_snapshots`: 4 rows
- `chain_metrics`: 1 row

**Note:** These are illustrative MOCK records uploaded manually. They are not live streaming records from the feed.

## 3. GCP Service Accounts

The following four service accounts were created:

| Service Account | Purpose |
|---|---|
| `sa-feed-runtime` | Runs the NIFTY feed service |
| `sa-scheduler-invoker` | Invokes the feed through Cloud Scheduler |
| `sa-pubsub-pusher` | Supports Pub/Sub push delivery |
| `sa-alerter-runtime` | Runs the alerting service |

### List service accounts

```powershell
gcloud iam service-accounts list --project=devops-activity-3b
```

### Configured IAM permissions

- `sa-feed-runtime`: BigQuery Data Editor on the `nifty_feed` dataset.
- `sa-feed-runtime`: BigQuery Job User at project level.
- `sa-feed-runtime`: Pub/Sub Publisher on the `nifty-snapshots` topic.

No service account keys were generated.

## 4. Pub/Sub Configuration

**Topic:** `nifty-snapshots`

**Intended push subscription:** `nifty-alerter-sub`

### Verify topic

```powershell
gcloud pubsub topics list --project=devops-activity-3b
```

### Verify topic permissions

```powershell
gcloud pubsub topics get-iam-policy nifty-snapshots --project=devops-activity-3b
```

### Current status

- Pub/Sub topic: Created successfully.
- Publisher permission: Configured.
- Push subscription: Pending.
- Cloud Run push delivery: Pending because Cloud Run is not deployed.


## 5. Cloud Storage Configuration

**Intended bucket:** `devops-activity-3b-nifty-raw`

**Location:** `asia-south1`

**Retention requirement:** 30 days.

### Intended configuration

- Store raw NIFTY snapshot JSON files.
- Enable uniform bucket-level access.
- Configure a lifecycle rule to delete objects after 30 days.

**Current status:** Bucket creation is blocked by the project's billing restriction.

## 6. Cloud Run Services

Two services are planned:

| Service | Purpose | Endpoints |
|---|---|---|
| `nifty-feed` | Collects and serves NIFTY snapshots | `/health`, `/collect`, `/latest` |
| `nifty-alerter` | Processes notifications and generates alerts | `/health`, `/pubsub` |

Both services are intended to be private.

**Current status:** Local Docker containers are running and tested. GCP Cloud Run deployment is pending because of the billing restriction.

## 7. Cloud Scheduler

**Intended job:** `nifty-collect-5min`

**Schedule:** `*/5 9-15 * * 1-5`

**Timezone:** `Asia/Kolkata`

### Verify Scheduler jobs

```powershell
gcloud scheduler jobs list --project=devops-activity-3b --location=asia-south1
```

**Current status:** Local Windows Task Scheduler collection is working every five minutes. GCP Cloud Scheduler has not been deployed.

## 8. Artifact Registry

**Intended repository:** `nifty-feed-repo`

**Location:** `asia-south1`

Purpose: Store Docker images for the feed and alerter services.

**Current status:** Repository creation is blocked by the project's billing restriction.

## 9. Secret Manager and Monitoring

### Secret Manager

**Intended secret:** `broker-api-key`

Purpose: Store broker credentials securely when live-data integration is configured.

**Current status:** Secret has not been created.

### Cloud Monitoring

Intended monitoring features:

- Log-based metric for alert events.
- Email notification policy.
- Monitoring for feed and alerter failures.

**Current status:** Monitoring alert policies have not been created.

## 10. GCP Deployment Status

| Component | Current status |
|---|---|
| Local Docker feed | Completed and tested |
| Local Docker alerter | Completed and tested |
| Local scheduled collection | Completed and tested |
| Local JSON archive | Completed and tested |
| Local 30-day retention cleanup | Completed and tested |
| BigQuery dataset | Created |
| BigQuery tables | Created |
| BigQuery mock records | Uploaded and verified |
| Four service accounts | Created |
| Feed service IAM permissions | Configured |
| Pub/Sub topic | Created |
| Pub/Sub Publisher permission | Configured |
| Cloud Storage bucket | Pending |
| Artifact Registry | Pending |
| Cloud Run services | Pending |
| Pub/Sub push subscription | Pending |
| Cloud Scheduler | Pending |
| Secret Manager | Pending |
| Cloud Monitoring alerts | Pending |

## 11. Billing Restriction

The GCP project is currently affected by a billing account restriction.

Some cloud resources cannot be created or deployed until the billing restriction is resolved.

Verified deployment blockers include:

- Artifact Registry returned `BILLING_DISABLED`.
- Cloud Storage bucket creation was unavailable.
- Cloud Scheduler deployment was blocked.
- No Cloud Run services were deployed.

**Important:** The local implementation and partial GCP configuration are completed. The full GCP architecture is not deployed.

No additional payment or billing change was performed as part of this assignment work.

## 12. Useful Verification Commands

### List Cloud Run services

```powershell
gcloud run services list --project=devops-activity-3b --region=asia-south1
```

### List Cloud Storage buckets

```powershell
gcloud storage buckets list --project=devops-activity-3b
```

### List Artifact Registry repositories

```powershell
gcloud artifacts repositories list --project=devops-activity-3b --location=asia-south1
```

### List Pub/Sub subscriptions

```powershell
gcloud pubsub subscriptions list --project=devops-activity-3b
```

### List Cloud Scheduler jobs

```powershell
gcloud scheduler jobs list --project=devops-activity-3b --location=asia-south1
```

---

**End of GCP Cheat Sheet - Activity 3C**


# NIFTY Option Feed - Architecture

## 1. Current Local Architecture

The application runs two Python services using Docker Compose.

- **Feed service:** Generates synthetic NIFTY option-chain data.
- **Snapshot storage:** Persists the latest snapshot and timestamped JSON archives in the shared `data/` volume.
- **Local retention:** Removes archived JSON snapshots older than 30 days.
- **Local event publishing:** Sends a `snapshot_ready` event to the alerter over HTTP.
- **Alerter service:** Evaluates PCR and India VIX thresholds.
- **Alert storage:** Appends triggered alerts to `data/alerts.log`.
- **Docker Compose:** Runs both services and mounts the shared data directory.
- **Local scheduling:** Windows Task Scheduler executes `scripts/collect.ps1` every five minutes and records execution results in `scripts/collection.log`.

### Local flow (implemented and tested)

```mermaid
flowchart TD
    A["Windows Task Scheduler"] -->|"Every 5 minutes"| B["collect.ps1"]
    B -->|"POST /collect"| C["NIFTY Feed Service"]
    C --> D["Generate mock NIFTY snapshot"]
    D --> E["Save latest snapshot and timestamped JSON archive"]
    E --> F["Local 30-day retention cleanup"]
    D --> G["Publish snapshot_ready event over HTTP"]
    G --> H["NIFTY Alerter Service"]
    H --> I["Evaluate PCR and VIX thresholds"]
    I --> J["Append triggered alerts to alerts.log"]

    subgraph DC["Docker Compose"]
        C
        H
    end
```

**Local implementation note:** Scheduled collection, HTTP notification delivery, JSON archiving, and retention cleanup were tested locally. This is not a deployed Google Cloud Scheduler or Cloud Storage lifecycle configuration.

## 2. Target GCP Architecture

This is the intended assignment architecture. **It has not yet been deployed or verified end-to-end in GCP.**

- **Cloud Scheduler:** Triggers collection every five minutes using OIDC authentication.
- **Cloud Run feed:** Hosts the private feed service.
- **Cloud Storage:** Stores raw JSON snapshots with a planned 30-day lifecycle policy.
- **BigQuery:** Stores option snapshots and chain metrics in the `nifty_feed` dataset.
- **Pub/Sub:** Publishes snapshot-ready events to the `nifty-snapshots` topic.
- **Push subscription:** Delivers events to the alerter using OIDC authentication.
- **Cloud Run alerter:** Hosts the private alert-processing service.
- **Secret Manager:** Stores broker credentials for a future live-data mode.
- **Artifact Registry:** Stores container images.
- **Cloud Logging and Cloud Monitoring:** Collect logs, create log-based metrics, and evaluate alert policies.

### Target GCP flow (planned; not deployed)

```mermaid
flowchart TD
    A["Cloud Scheduler"] -->|"OIDC authenticated request"| B["Private Cloud Run: nifty-feed"]
    B --> C["Cloud Storage: raw JSON snapshots"]
    B --> D["BigQuery: nifty_feed dataset"]
    B --> E["Pub/Sub: nifty-snapshots topic"]
    E --> F["Push subscription"]
    F -->|"OIDC authenticated push"| G["Private Cloud Run: nifty-alerter"]
    G --> H["Cloud Logging"]
    H --> I["Log-based metrics"]
    I --> J["Cloud Monitoring"]
    J --> K["Email alert notifications"]

    L["Artifact Registry"] -. "container images" .-> B
    L -. "container images" .-> G
    M["Secret Manager"] -. "credentials when live mode is configured" .-> B
```

## 3. Security and IAM

### Security design

- Cloud Run services should remain private.
- Cloud Scheduler and Pub/Sub push delivery should use OIDC authentication.
- Service accounts should follow least-privilege IAM.
- Broker credentials should be stored in Secret Manager.
- Never commit credentials or API keys to GitHub.
- Service account keys were not created for this implementation.

### Verified IAM configuration

| Service account | Permission | Scope | Status |
|---|---|---|---|
| `sa-feed-runtime` | BigQuery Data Editor | `nifty_feed` dataset | Configured |
| `sa-feed-runtime` | BigQuery Job User | GCP project | Configured |
| `sa-feed-runtime` | Pub/Sub Publisher | `nifty-snapshots` topic | Configured |
| `sa-scheduler-invoker` | No role verified | Pending | Not configured |
| `sa-pubsub-pusher` | No role verified | Pending | Not configured |
| `sa-alerter-runtime` | No role verified | Pending | Not configured |

All four service accounts were created successfully. The listed permissions reflect the verified IAM configuration; remaining runtime and invocation permissions are pending cloud deployment.

## 4. Deployment Status

| Component | Status |
|---|---|
| Feed service | Local tested |
| Alerter service | Local tested |
| Docker containers | Built and tested locally |
| Mock snapshot generation | Tested |
| Local HTTP event delivery | Tested |
| Local alert processing | Tested |
| Windows Task Scheduler collection | Tested; five-minute interval |
| Local JSON snapshot archive | Tested |
| Local 30-day retention cleanup | Implemented and tested |
| BigQuery dataset `nifty_feed` | Created in `asia-south1` |
| BigQuery `option_snapshots` | Created; 4 illustrative mock rows loaded |
| BigQuery `chain_metrics` | Created; 1 illustrative mock row loaded |
| Pub/Sub topic `nifty-snapshots` | Created; push subscription pending |
| Service accounts | 4 created |
| IAM permissions | Partially configured; see verified IAM table |
| Cloud Storage bucket | Blocked by billing restriction |
| Artifact Registry | Blocked by billing restriction |
| Cloud Run services | Not deployed |
| Cloud Scheduler | Not deployed |
| Secret Manager | Pending |
| Cloud Monitoring | Not configured |

### Deployment limitation

The complete GCP pipeline could not be deployed because the project's billing account is restricted.

Artifact Registry creation returned `403 BILLING_DISABLED`. Cloud Storage bucket creation was also blocked. Cloud Run deployment and the remaining cloud integrations therefore remain pending.

### Data and validation note

BigQuery contains illustrative synthetic mock records loaded through manual CSV batch uploads. These records are not live NSE market data and are not automatically streamed from the local feed.

The local HTTP push-delivery test is not an actual Google Cloud Pub/Sub push subscription. Similarly, local Windows Task Scheduler automation and JSON retention are not evidence of deployed Google Cloud Scheduler or Cloud Storage lifecycle policies.

**Overall status:** Local implementation and testing are complete for the documented components. Partial GCP setup is complete, but end-to-end cloud deployment remains pending due to the billing restriction.
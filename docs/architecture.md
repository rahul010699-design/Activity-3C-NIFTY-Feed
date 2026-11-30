# NIFTY Option Feed - Architecture

## 1. Current Local Architecture

The application runs two Python services using Docker Compose.

- **Feed service:** Generates synthetic NIFTY option-chain data.
- **Snapshot storage:** Persists the latest snapshot in the shared `data/` volume.
- **Local event publishing:** Sends a `snapshot_ready` event to the alerter over HTTP.
- **Alerter service:** Evaluates PCR and India VIX thresholds.
- **Alert storage:** Appends triggered alerts to `data/alerts.log`.
- **Docker Compose:** Runs both services and mounts the shared data directory.

### Local flow (implemented and tested)

```mermaid
flowchart TD
    A["POST /collect"] --> B["NIFTY Feed Service"]
    B --> C["Generate mock NIFTY snapshot"]
    C --> D["Persist latest_snapshot.json"]
    C --> E["Publish snapshot_ready event over HTTP"]
    E --> F["NIFTY Alerter Service"]
    F --> G["Evaluate PCR and VIX thresholds"]
    G --> H["Append triggered alerts to alerts.log"]

    subgraph DC["Docker Compose"]
        B
        F
    end

    D -. "shared data volume" .- F
```

## 2. Target GCP Architecture

This is the intended assignment architecture. **It has not yet been deployed or verified in GCP.**

- **Cloud Scheduler:** Triggers collection every five minutes using OIDC authentication.
- **Cloud Run feed:** Hosts the private feed service.
- **Cloud Storage:** Stores raw JSON snapshots.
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

## 3. Security

- Cloud Run services should remain private.
- Cloud Scheduler and Pub/Sub push delivery should use OIDC authentication.
- Service accounts should follow least-privilege IAM.
- Broker credentials should be stored in Secret Manager.
- Never commit credentials or API keys to GitHub.

## 4. Deployment Status

| Component | Status |
|---|---|
| Feed service | Local tested |
| Alerter service | Local tested |
| Docker containers | Tested |
| Mock snapshot generation | Tested |
| Local alert processing | Tested |
| Cloud Storage | Pending |
| BigQuery | Pending |
| Pub/Sub | Pending |
| Cloud Run | Pending |
| Cloud Scheduler | Pending |
| Cloud Monitoring | Pending |

GCP deployment is pending because the project's billing account is restricted. The GCP architecture above is a target design, not evidence of a completed cloud deployment.
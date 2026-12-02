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
| Docker containers | Built and tested locally |
| Mock snapshot generation | Tested |
| Local alert processing | Tested |
| BigQuery dataset `nifty_feed` | Created in `asia-south1` |
| BigQuery `option_snapshots` | Created; 4 mock rows loaded |
| BigQuery `chain_metrics` | Created; 1 mock row loaded |
| Pub/Sub topic `nifty-snapshots` | Created; push subscription pending |
| Service accounts | 4 created |
| IAM permissions | Partially configured |
| Cloud Storage bucket | Blocked by billing restriction |
| Artifact Registry | Blocked by billing restriction |
| Cloud Run services | Pending; deployment blocked |
| Cloud Scheduler | Pending |
| Secret Manager | Pending |
| Cloud Monitoring | Pending |

**Deployment note:** Partial GCP setup is complete. BigQuery dataset and tables contain illustrative mock records, the Pub/Sub topic exists, and four service accounts have been created. The complete cloud pipeline is not deployed. Artifact Registry creation returned `403 BILLING_DISABLED`, and the project's billing restriction prevents further deployment.

**GCP deployment status:** Partial setup completed. BigQuery dataset and tables contain sample mock records, four service accounts have been created, and the Pub/Sub topic exists. However, the end-to-end GCP pipeline is not deployed.

The project's billing account restriction currently prevents Artifact Registry and Cloud Run deployment. Cloud Storage is also unavailable. Remaining GCP components and integrations are therefore pending. Local Docker testing is complete, but local tests are not evidence of a deployed cloud pipeline.
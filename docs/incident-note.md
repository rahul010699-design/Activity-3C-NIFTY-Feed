# NIFTY Option Feed - Incident and Validation Note

## Additional Local Validation - 28 November 2026

### Integration Testing

The NIFTY Feed and NIFTY Alerter services were successfully tested using Docker Compose.

**Verified results:**

- Both Docker containers started successfully.
- Feed health endpoint returned a healthy status.
- Alerter health endpoint returned a healthy status.
- Feed successfully generated mock NIFTY snapshots.
- Snapshot-ready notifications were successfully processed by the alerter.
- PCR_LOW and PCR_HIGH alert conditions were tested.
- VIX_JUMP alert condition was verified.
- Alert records were persisted in `alerts.log`.
- IST timestamp correction was verified using Asia/Kolkata timezone (+05:30).

### Final Configuration

- PCR_LOW: 0.70
- PCR_HIGH: 1.30
- VIX_JUMP_PCT: 10.0

### GCP Deployment Limitation

GCP resource creation was blocked by the billing account's delinquent status. The storage bucket creation request returned HTTP 403.

The implementation was continued locally using Docker Compose.

Cloud deployment and GCP monitoring remain pending. No claim is made that these cloud services were successfully deployed.

### Conclusion

The local mock-mode application and feed-to-alerter integration were successfully validated. GCP deployment requires restoration of eligible billing access.

---

## Current GCP Progress - 2 December 2026

### Completed

- Created the BigQuery dataset `nifty_feed` in `asia-south1`.
- Created the `option_snapshots` and `chain_metrics` tables.
- Loaded 4 illustrative mock option records and 1 mock chain-metrics record.
- Created the Pub/Sub topic `nifty-snapshots`.
- Created four service accounts for the planned architecture.

### Blocked

- Artifact Registry repository creation returned `403 BILLING_DISABLED`.
- Cloud Storage bucket creation is blocked by the billing restriction.
- Cloud Run deployment and the remaining cloud integration are pending.

### Workaround and Validation

- Built both Docker images locally.
- Ran the feed and alerter using Docker Compose.
- Verified mock snapshot generation and local alert processing.
- Loaded sample CSV records into BigQuery successfully.

### Impact

The complete GCP pipeline could not be deployed because the project's billing account is restricted. Local testing and the completed GCP resources are retained as partial implementation evidence.

**Data note:** All loaded market records are synthetic mock data, not live NSE data.

---

## Additional Local Push-Delivery Validation - 3 December 2026

### Local Pub/Sub Push-Delivery Simulation

The feed-to-alerter notification workflow was tested locally using Docker Compose to simulate Pub/Sub push delivery.

**Verified results:**

- Feed service successfully generated a mock NIFTY snapshot.
- Snapshot was saved to the local JSON archive.
- Feed reported successful notification delivery (`published: true`).
- Alerter received the HTTP POST request at `/pubsub`.
- Alerter returned HTTP 200 for the notification request.
- Alert processing was verified through the local alert log.
- A `PCR_HIGH` alert was generated and persisted successfully.

**Sample alert:**

- Timestamp: `2026-12-03T10:10:19+05:30`
- Symbol: `NIFTY`
- Data mode: `MOCK`
- Alert type: `PCR_HIGH`
- Message: `PCR is above threshold: 1.693`

### Local Scheduled Collection and Retention

- Configured Windows Task Scheduler to execute `scripts/collect.ps1` every five minutes.
- Verified successful scheduled collection through `scripts/collection.log`.
- Verified that scheduled runs generated new JSON snapshots in the local archive.
- Implemented local cleanup of archived JSON snapshots older than 30 days.
- Verified the retention-cleanup behavior.

**Limitation:** This is local Windows Task Scheduler automation and local file retention. It is not Google Cloud Scheduler or a Cloud Storage lifecycle policy.

### GCP IAM Configuration

The following permissions were configured and verified:

| Service account | Permission | Scope |
|---|---|---|
| `sa-feed-runtime` | BigQuery Data Editor | `nifty_feed` dataset |
| `sa-feed-runtime` | BigQuery Job User | Project |
| `sa-feed-runtime` | Pub/Sub Publisher | `nifty-snapshots` topic |
| `sa-scheduler-invoker` | No role verified | Pending |
| `sa-pubsub-pusher` | No role verified | Pending |
| `sa-alerter-runtime` | No role verified | Pending |

The four service accounts were created successfully. The remaining permissions depend on the pending Cloud Run and Pub/Sub push deployment.

### Validation Conclusion

The local feed-to-alerter notification pipeline, five-minute scheduled collection, JSON snapshot archive, and 30-day local retention behavior were successfully verified.

**GCP deployment limitation:** The local HTTP push-delivery simulation is not an actual Google Cloud Pub/Sub push subscription. Cloud Run services, the Pub/Sub push subscription, Cloud Scheduler job, Cloud Storage bucket, and Cloud Monitoring alert policies remain pending because of the project's billing restriction.

The BigQuery dataset, tables, sample mock records, service accounts, and Pub/Sub topic are the completed GCP resources documented in this note.
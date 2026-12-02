\## Additional Local Validation – 28 November 2026



\### Integration Testing



The NIFTY Feed and NIFTY Alerter services were successfully tested using Docker Compose.



\*\*Verified results:\*\*



\- Both Docker containers started successfully.

\- Feed health endpoint returned a healthy status.

\- Alerter health endpoint returned a healthy status.

\- Feed successfully generated mock NIFTY snapshots.

\- Snapshot-ready notifications were successfully processed by the alerter.

\- PCR\_LOW and PCR\_HIGH alert conditions were tested.

\- VIX\_JUMP alert condition was verified.

\- Alert records were persisted in `alerts.log`.

\- IST timestamp correction was verified using Asia/Kolkata timezone (+05:30).



\### Final Configuration



\- PCR\_LOW: 0.70

\- PCR\_HIGH: 1.30

\- VIX\_JUMP\_PCT: 10.0



\### GCP Deployment Limitation



GCP resource creation was blocked by the billing account's delinquent status. The storage bucket creation request returned HTTP 403.



The implementation was continued locally using Docker Compose.



Cloud deployment and GCP monitoring remain pending. No claim is made that these cloud services were successfully deployed.



### Conclusion



The local mock-mode application and feed-to-alerter integration were successfully validated. GCP deployment requires restoration of eligible billing access.

##  Current GCP Progress — 2 December 2026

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

### Workaround and validation
- Built both Docker images locally.
- Ran the feed and alerter using Docker Compose.
- Verified mock snapshot generation and local alert processing.
- Loaded sample CSV records into BigQuery successfully.

### Impact
The complete GCP pipeline could not be deployed because the project's billing account is restricted. Local testing and the completed GCP resources are retained as partial implementation evidence.

**Data note:** All loaded market records are synthetic mock data, not live NSE data.

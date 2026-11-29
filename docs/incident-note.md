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



\### Conclusion



The local mock-mode application and feed-to-alerter integration were successfully validated. GCP deployment requires restoration of eligible billing access.


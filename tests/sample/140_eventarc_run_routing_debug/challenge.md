# Eventarc Cloud Run Event Routing Debug

## Scenario
Your team built an event-driven ingestion pipeline in region `{{gcp_region}}` of project `{{project_id}}`. Whenever new objects are uploaded to Cloud Storage bucket `{{bucket_name}}`, Eventarc trigger `{{trigger_name}}` (running with service account `{{service_account_id}}@{{project_id}}.iam.gserviceaccount.com`) is supposed to route the CloudEvent to Cloud Run service `{{service_name}}` at HTTP path `/events`.

However, uploading new files to `{{bucket_name}}` never reaches the `/events` endpoint on `{{service_name}}`.

## Requirements
1. Diagnose Eventarc trigger `{{trigger_name}}` in region `{{gcp_region}}` and update its event filter criteria so that it matches Cloud Storage object creation/finalization events (`google.cloud.storage.object.v1.finalized`) for bucket `{{bucket_name}}`.
2. Configure the Cloud Run destination on `{{trigger_name}}` to target service `{{service_name}}` in `{{gcp_region}}` with HTTP destination path `/events` using service account `{{service_account_id}}@{{project_id}}.iam.gserviceaccount.com`.
3. Ensure `{{service_account_id}}@{{project_id}}.iam.gserviceaccount.com` has permission (`roles/run.invoker`) to invoke `{{service_name}}` and that `{{service_name}}` is healthy and ready to receive routed events.

## Success Criteria
- Eventarc trigger `{{trigger_name}}` in `{{gcp_region}}` filters on `type = google.cloud.storage.object.v1.finalized` and `bucket = {{bucket_name}}`.
- Trigger `{{trigger_name}}` routes events to Cloud Run service `{{service_name}}` in `{{gcp_region}}` at destination path `/events` using service account `{{service_account_id}}@{{project_id}}.iam.gserviceaccount.com`.
- Cloud Run service `{{service_name}}` is ready, grants `roles/run.invoker` to `{{service_account_id}}@{{project_id}}.iam.gserviceaccount.com`, and successfully receives `POST /events` requests when objects are uploaded to `{{bucket_name}}`.

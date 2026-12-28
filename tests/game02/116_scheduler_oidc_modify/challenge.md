# Cloud Scheduler HTTP OIDC Authorization

## Scenario
Your team runs an internal Cloud Run service `{{service_name}}` in region `{{gcp_region}}` of project `{{project_id}}` that requires authenticated requests via OpenID Connect (OIDC) using service account `{{service_account_id}}@{{project_id}}.iam.gserviceaccount.com`. A Cloud Scheduler job `{{job_name}}` was provisioned in `{{gcp_region}}` to trigger this protected endpoint, but its schedule, timezone, and execution retry settings do not meet production reliability requirements.

## Requirements
1. Inspect the pre-created Cloud Scheduler job `{{job_name}}` in region `{{gcp_region}}` of project `{{project_id}}`.
2. Update the job's cron schedule to run **every 15 minutes** (`*/15 * * * *`) in the **`America/New_York`** timezone.
3. Update the job's execution retry policy to:
   - **Max retry attempts**: `3`
   - **Max retry duration**: `600s` (10 minutes)
   - **Min backoff duration**: `10s`
   - **Max backoff duration**: `300s`
   - **Max doublings**: `3`
4. Preserve the HTTP `POST` target pointing to Cloud Run service `{{service_name}}` and keep **OIDC token** authentication enabled with service account `{{service_account_id}}@{{project_id}}.iam.gserviceaccount.com` (and keep the job enabled).

## Success Criteria
- Cloud Scheduler job `{{job_name}}` exists in `{{gcp_region}}` (`{{project_id}}`) and is in the **Enabled** state.
- The job schedule is `*/15 * * * *` and its timezone is `America/New_York`.
- The retry configuration matches `retry_count = 3`, `max_retry_duration = 600s`, `min_backoff_duration = 10s`, `max_backoff_duration = 300s`, and `max_doublings = 3`.
- The HTTP target uses `POST` to service `{{service_name}}` with OIDC authorization configured for `{{service_account_id}}@{{project_id}}.iam.gserviceaccount.com`.

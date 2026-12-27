# Cloud Run Secret Manager Integration Debug

## Scenario
Your team operates a Cloud Run service `{{service_name}}` in region `{{gcp_region}}` of project `{{project_id}}` using the dedicated runtime service account `{{service_account_id}}@{{project_id}}.iam.gserviceaccount.com`. An API credential is stored in Secret Manager as `{{secret_id}}`, but attempts to wire `{{secret_id}}` into `{{service_name}}` as an environment variable fail deployment startup due to insufficient IAM permissions on the runtime service account. Currently, `{{service_name}}` is running with a placeholder value for `APP_API_KEY` instead of securely reading from Secret Manager.

## Requirements
1. Grant the least-privilege IAM role `roles/secretmanager.secretAccessor` (**Secret Manager Secret Accessor**) on secret `{{secret_id}}` to the runtime service account `{{service_account_id}}@{{project_id}}.iam.gserviceaccount.com` (do not assign overly broad roles such as `roles/secretmanager.admin`).
2. Update Cloud Run service `{{service_name}}` in `{{gcp_region}}` so that environment variable `APP_API_KEY` references secret `{{secret_id}}` at version `latest` (replacing the placeholder value) while continuing to run as `{{service_account_id}}@{{project_id}}.iam.gserviceaccount.com`.

## Success Criteria
- Runtime service account `{{service_account_id}}@{{project_id}}.iam.gserviceaccount.com` holds `roles/secretmanager.secretAccessor` on secret `{{secret_id}}` without over-privileged admin roles.
- Cloud Run service `{{service_name}}` in `{{gcp_region}}` is healthy with an active ready revision running under `{{service_account_id}}@{{project_id}}.iam.gserviceaccount.com`.
- Environment variable `APP_API_KEY` on `{{service_name}}` is bound to Secret Manager secret `{{secret_id}}` (`latest` version) rather than a plaintext literal.

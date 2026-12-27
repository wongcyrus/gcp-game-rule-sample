# BigQuery Authorized View Access Debug

## Scenario
Your analytics team exposes aggregated order metrics through a BigQuery reporting view `{{reporting_view_id}}` in dataset `{{reporting_dataset_id}}` (region `{{gcp_region}}`, project `{{project_id}}`). The view reads from a sensitive raw transactions table `{{source_table_id}}` in dataset `{{source_dataset_id}}`, which contains customer email addresses. Reporting consumer service account `{{viewer_sa_id}}@{{project_id}}.iam.gserviceaccount.com` already has read access to `{{reporting_dataset_id}}` and job execution permissions, yet queries against `{{reporting_view_id}}` fail with an access-denied error on `{{source_dataset_id}}`.

## Requirements
1. Diagnose why reporting consumer `{{viewer_sa_id}}@{{project_id}}.iam.gserviceaccount.com` receives access-denied errors when querying `{{project_id}}.{{reporting_dataset_id}}.{{reporting_view_id}}`.
2. Authorize view `{{project_id}}.{{reporting_dataset_id}}.{{reporting_view_id}}` on source dataset `{{source_dataset_id}}` so queries through the reporting view succeed.
3. Preserve least-privilege isolation: do **not** grant `{{viewer_sa_id}}@{{project_id}}.iam.gserviceaccount.com` direct access to `{{source_dataset_id}}` or raw table `{{source_table_id}}`.

## Success Criteria
- Both datasets `{{source_dataset_id}}` and `{{reporting_dataset_id}}` exist in project `{{project_id}}` (`{{gcp_region}}`), containing `{{source_table_id}}` and view `{{reporting_view_id}}` respectively.
- Reporting view `{{reporting_view_id}}` is listed as an **authorized view** on source dataset `{{source_dataset_id}}`.
- Service account `{{viewer_sa_id}}@{{project_id}}.iam.gserviceaccount.com` retains **BigQuery Data Viewer** access on `{{reporting_dataset_id}}` and has **no** direct access on `{{source_dataset_id}}`.
- Querying `{{project_id}}.{{reporting_dataset_id}}.{{reporting_view_id}}` returns aggregated regional order counts and totals without exposing `customer_email`.

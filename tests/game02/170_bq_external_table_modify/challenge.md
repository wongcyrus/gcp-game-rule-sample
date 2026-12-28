# BigQuery External Table Configuration Modify

## Scenario
Your analytics team created a BigQuery external table `{{table_id}}` inside dataset `{{dataset_id}}` (project `{{project_id}}`, region `{{gcp_region}}`) pointing directly to `orders.csv` in Cloud Storage bucket `{{bucket_name}}`. However, queries against `{{table_id}}` currently fail with schema conversion errors because the external data configuration does not skip the CSV header row and has schema autodetect disabled.

## Requirements
1. Inspect the CSV object `orders.csv` in Cloud Storage bucket `{{bucket_name}}` and the external table `{{project_id}}.{{dataset_id}}.{{table_id}}` in region `{{gcp_region}}`.
2. Update the external data configuration of `{{project_id}}.{{dataset_id}}.{{table_id}}` so that:
   - Source format remains `CSV` pointing to `gs://{{bucket_name}}/orders.csv`.
   - Leading header rows skipped (`skip_leading_rows`) is set to `1`.
   - Schema autodetect (`autodetect`) is enabled (`true`).
3. Confirm that SQL queries against `{{project_id}}.{{dataset_id}}.{{table_id}}` execute cleanly without schema conversion errors and return the parsed order records.

## Success Criteria
- BigQuery dataset `{{dataset_id}}` and external table `{{table_id}}` exist in project `{{project_id}}` (location `{{gcp_region}}`).
- External table `{{table_id}}` points to `gs://{{bucket_name}}/orders.csv` with format `CSV`, `skip_leading_rows = 1`, and `autodetect = true`.
- Querying `{{project_id}}.{{dataset_id}}.{{table_id}}` succeeds without conversion errors and returns all 3 CSV data rows (excluding the header row).

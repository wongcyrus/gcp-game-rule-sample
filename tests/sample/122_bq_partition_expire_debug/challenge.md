# BigQuery Partitioned Table Expiration Debug

## Scenario
Your analytics pipeline ingests daily event records into a pre-created BigQuery time-partitioned table `{{table_id}}` inside dataset `{{dataset_id}}` (region `{{gcp_region}}`, project `{{project_id}}`). Recently, downstream analysts and reporting jobs started failing when running full-table aggregation queries without a partition filter, and historical records older than a day are prematurely expiring due to an overly aggressive partition expiration policy.

## Requirements
1. Inspect partitioned BigQuery table `{{project_id}}.{{dataset_id}}.{{table_id}}` in region `{{gcp_region}}` and identify why filterless queries fail and why ingested partitions expire too quickly.
2. Disable the mandatory partition filter requirement on `{{table_id}}` while keeping its `DAY` time-partitioning on `event_date` intact.
3. Update the partition expiration policy on `{{table_id}}` to retain partitions for **30 days** (`2592000000` milliseconds) instead of 1 day.

## Success Criteria
- BigQuery dataset `{{dataset_id}}` and table `{{table_id}}` exist in project `{{project_id}}` (location `{{gcp_region}}`) with `DAY` time-partitioning on column `event_date`.
- Mandatory partition filtering (`require_partition_filter`) is disabled on `{{table_id}}` so analytical queries without a `WHERE event_date` filter execute cleanly.
- Partition expiration on `{{table_id}}` is enabled and configured to **30 days** (`2592000000` ms).
- Ingested event records in `{{project_id}}.{{dataset_id}}.{{table_id}}` are successfully returned by queries that do not specify a partition filter.

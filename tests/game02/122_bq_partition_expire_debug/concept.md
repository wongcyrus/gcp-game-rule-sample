# BigQuery Time-Partitioned Tables, Expiration, and Partition Filters

## What Is Table Partitioning in BigQuery?
In BigQuery, a **partitioned table** divides a large table into smaller, manageable segments called **partitions** based on a column such as a `DATE`, `TIMESTAMP`, or `DATETIME` field (time-unit column partitioning), ingestion time, or an integer range.

Time-partitioning offers two primary operational benefits:
- **Query performance and cost reduction**: When a query includes a `WHERE` filter on the partitioning column, BigQuery performs **partition pruning**—scanning only the matching partitions instead of the entire table.
- **Automated lifecycle management**: Partition expiration policies automatically delete partitions once their age exceeds a configured threshold, controlling storage costs without manual `DELETE` jobs.

## Partition Expiration Policies
A **partition expiration** (`partition_expiration_days` in SQL or `expiration_ms` in the BigQuery API) controls how long BigQuery retains data in each partition before automatically deleting it:
- **Evaluating partition age**: For a `DAY`-partitioned table on a `DATE` column, BigQuery measures partition age relative to the partition boundary date plus the configured expiration window (in milliseconds, where `1 day = 86,400,000 ms` and `30 days = 2,592,000,000 ms`).
- **Common pitfalls**:
  - Setting an excessively short expiration (such as 1 day) causes historical backfill data or multi-day analytics partitions to be purged before downstream pipelines consume them.
  - Leaving partition expiration unset (`NULL`) keeps all partitions indefinitely, increasing long-term active/long-term storage charges when old logs or events are no longer needed.

## Mandatory Partition Filters (`require_partition_filter`)
When `require_partition_filter` is enabled (`true`) on a partitioned table, BigQuery rejects any `SELECT`, `UPDATE`, or `DELETE` query that does not include a constant filter expression over the partitioning column capable of partition elimination.

- **When to enable it**: Useful on multi-terabyte event tables where accidental full-table scans (`SELECT * FROM ...`) by ad-hoc users could incur high on-demand query costs.
- **When to disable it**: If legitimate BI dashboards, `COUNT(*)` health checks, or cross-partition aggregations intentionally query the full table—or if the table is modest in size—requiring a partition filter breaks standard queries with `Cannot query over table ... without a filter over column(s) ... that can be used for partition elimination`.

## Modifying Partition Options Safely
In BigQuery, structural attributes such as the partitioning type (`DAY`) and partitioning column (`event_date`) are immutable after table creation, whereas operational policies like `require_partition_filter` and `partition_expiration_days` can be updated in-place via `ALTER TABLE ... SET OPTIONS (...)` or the Google Cloud Console **Details** panel without copying or recreating table data.

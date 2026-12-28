# Filtering Telemetry with Cloud Logging Log Router Sinks

## How Cloud Logging Log Router Sinks Work
Every log entry ingested by Google Cloud Logging passes through the **Logs Router**, which evaluates each entry against all sinks configured at the project, folder, or organization level. A **Log Router sink** specifies:

- **Destination**: Where matching log entries are exported—such as a **Cloud Storage** bucket (for long-term archival), **BigQuery** dataset (for SQL analytics), **Pub/Sub** topic (for streaming pipelines), or another **Cloud Logging** bucket.
- **Inclusion filter**: A Cloud Logging query expression determining which log entries are routed to the destination.
- **Exclusion filters**: Optional secondary filters that drop specific subsets of matched entries before export.
- **Writer identity**: A Google-managed service account created when `unique_writer_identity` is enabled, which must be granted write permissions on the destination resource (for example, `roles/storage.objectCreator` on a Cloud Storage bucket).

## Understanding Cloud Logging Severity Levels
Cloud Logging orders log severities numerically from lowest to highest:

1. `DEFAULT` (0)
2. `DEBUG` (100)
3. `INFO` (200)
4. `NOTICE` (300)
5. `WARNING` (400)
6. `ERROR` (500)
7. `CRITICAL` (600)
8. `ALERT` (700)
9. `EMERGENCY` (800)

Because `severity` is an ordered enum, relational operators work directly in inclusion filters:

- `severity >= INFO` matches `INFO`, `NOTICE`, `WARNING`, `ERROR`, `CRITICAL`, `ALERT`, and `EMERGENCY`.
- `severity >= WARNING` matches `WARNING`, `ERROR`, `CRITICAL`, `ALERT`, and `EMERGENCY` while excluding `DEFAULT`, `DEBUG`, `INFO`, and `NOTICE`.
- `severity >= ERROR` drops `WARNING` events—which can hide early signs of saturation, retries, or deprecation issues.

## Inclusion Filters vs. Exclusion Filters
- **Inclusion filters** on a custom sink define **what to export** (`Choose logs to include in sink`). Updating a sink's inclusion filter from `severity >= INFO` to `severity >= WARNING` narrows what gets exported to the destination without affecting what Cloud Logging retains in `_Default` unless `_Default` itself is modified.
- **Exclusion filters** define **what to drop** (`Choose logs to filter out of sink`). Confusing the two (for example, putting `severity < WARNING` into an inclusion filter) would invert the routing and export only low-severity noise.

## Operational Best Practices
1. **Least-Volume Exports**: Route only actionable severities (`severity >= WARNING`) or targeted audit/resource types to archival Cloud Storage buckets to control storage and Class A object-creation costs.
2. **Preserve Writer Identity Permissions**: Whenever you modify a sink's filter, keep its destination and unique writer identity intact so exports continue without permission errors.
3. **Test Queries in Logs Explorer**: Validate filter expressions in **Logs Explorer** before saving them on a production sink to confirm that critical `WARNING` and `ERROR` records are captured.

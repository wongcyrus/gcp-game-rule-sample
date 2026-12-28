# Cloud Monitoring Log-Based Metric Debug

## Scenario
Your team relies on a pre-created Cloud Logging log-based counter metric `{{metric_name}}` in project `{{project_id}}` to track incoming application errors written to log `{{log_name}}`. Although application error entries (`ERROR` severity) are arriving in Cloud Logging, the counter metric remains at zero and downstream Cloud Monitoring alerts never fire because of an invalid severity filter expression on the metric.

## Requirements
1. Inspect log-based counter metric `{{metric_name}}` in project `{{project_id}}` and identify why it fails to match `ERROR` log entries from `{{log_name}}`.
2. Update the filter criteria of `{{metric_name}}` so that it counts `ERROR` severity log entries scoped to log `projects/{{project_id}}/logs/{{log_name}}` while keeping its counter (`DELTA` / `INT64`) metric type intact.

## Success Criteria
- Log-based metric `{{metric_name}}` remains a counter (`DELTA`, `INT64`) metric in project `{{project_id}}`.
- The metric filter on `{{metric_name}}` is scoped to log `{{log_name}}` and matches `ERROR` severity log entries (instead of `DEBUG`, `INFO`, `NOTICE`, or `WARNING`).
- Newly emitted `ERROR` log entries in `{{log_name}}` produce positive counter increments in Cloud Monitoring for `logging.googleapis.com/user/{{metric_name}}`.

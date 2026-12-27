# Cloud Logging Log-Based Metrics and Cloud Monitoring Alerting

## What Are Log-Based Metrics?
Log-based metrics bridge **Cloud Logging** and **Cloud Monitoring** by turning matching log entries into numeric time-series metrics. Instead of shipping logs to an external aggregator just to count errors or measure latency, Cloud Logging evaluates a filter against every incoming log entry in real time and publishes matching counts or distributions under the `logging.googleapis.com/user/` metric namespace.

There are two kinds of user-defined log-based metrics:
- **Counter metrics** (`DELTA` / `INT64`): Increment by `1` each time a log entry matches the filter. Ideal for tracking application error rates, HTTP 5xx spikes, or authentication failures.
- **Distribution metrics** (`DELTA` / `DISTRIBUTION`): Extract a numeric field (such as request latency or payload size) from matching log entries into histogram buckets.

## Designing Accurate Logging Filters
A log-based metric is only as reliable as its **Cloud Logging filter expression**. Common pitfalls when writing or debugging filters include:
- **Mismatched severity**: Cloud Logging defines ordered severity levels (`DEFAULT`, `DEBUG`, `INFO`, `NOTICE`, `WARNING`, `ERROR`, `CRITICAL`, `ALERT`, `EMERGENCY`). Filtering on `severity="DEBUG"` or `severity="WARNING"` misses `ERROR` events, whereas `severity="ERROR"` matches exact `ERROR` entries and `severity>=ERROR` captures `ERROR` through `EMERGENCY`.
- **Missing log or resource scope**: Unscoped filters like `severity="ERROR"` alone count errors across every service in the project, creating noisy alerts and inflating cardinality. Scoping with `logName="projects/<PROJECT_ID>/logs/<LOG_ID>"` or `resource.type=...` isolates the target workload.
- **Case sensitivity and quoting**: Field names in Cloud Logging queries (`logName`, `severity`, `jsonPayload.status`) are case-sensitive, and string values containing slashes or punctuation should be double-quoted.

## Connecting Log-Based Metrics to Cloud Monitoring Alert Policies
Once a user-defined log-based metric `logging.googleapis.com/user/<metric-name>` receives matching log entries, **Cloud Monitoring** can chart it in dashboards and trigger **Alert Policies**:
1. **Condition Threshold**: An alert policy evaluates the aligned time series (for example, aligning a `DELTA` counter with `ALIGN_RATE` or `ALIGN_DELTA` over a 60-second window) against a threshold such as `> 0` or `> 5`.
2. **Alignment and Propagation**: Log-based metric data points typically appear in Cloud Monitoring within 1–2 minutes after matching logs are ingested.
3. **Notification Channels**: When the condition breaches for the configured duration, Cloud Monitoring notifies responders via email, Slack, PagerDuty, Pub/Sub, or webhooks.

## Operational Best Practices
- Test filter expressions in **Logs Explorer** before saving changes to a production log-based metric.
- Keep metric labels low-cardinality (avoid extracting user IDs, request IDs, or timestamps as metric labels) to prevent metric quota exhaustion.
- Pair log-based counter metrics with **Cloud Monitoring Alert Policies** and explicit alignment periods so transient single-log blips and sustained error bursts trigger the intended severity of alert.

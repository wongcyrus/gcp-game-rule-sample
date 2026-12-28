# Controlling Log Ingestion Volume with Cloud Logging Exclusion Filters

## Why Filter Logs Before Ingestion?
Modern cloud applications generate large volumes of telemetry: load balancer health probes running every few seconds, debug traces, and routine `INFO` request logs. While valuable during active development, ingesting every low-value log entry at scale increases **Cloud Logging** billing and makes it harder to find critical incident signals in **Logs Explorer**.

**Exclusion filters** allow you to drop matching log entries before Cloud Logging ingests and stores them in log buckets, reducing ingestion charges without modifying application code.

## How Cloud Logging Exclusion Filters Work
When logs arrive at the Cloud Logging API, the **Logs Router** evaluates each entry against configured log sinks and exclusion rules:

- **Filter expression**: Uses the Cloud Logging query language to match log entries by fields such as `httpRequest.status`, `httpRequest.requestUrl`, `resource.type`, `logName`, or `severity`.
- **Disabled flag**: Allows operators to temporarily pause an exclusion rule during an incident or debugging session without deleting the filter definition.
- **Retaining essential telemetry**: Well-crafted exclusions target noisy patterns (such as HTTP `200` health checks) and low-severity levels (`severity < WARNING`) so `WARNING`, `ERROR`, `CRITICAL`, `ALERT`, and `EMERGENCY` records remain searchable.

## Cloud Logging Severity Hierarchy
Cloud Logging evaluates `severity` as an ordered enumeration from lowest to highest:

1. `DEFAULT` (0)
2. `DEBUG` (100)
3. `INFO` (200)
4. `NOTICE` (300)
5. `WARNING` (400)
6. `ERROR` (500)
7. `CRITICAL` (600)
8. `ALERT` (700)
9. `EMERGENCY` (800)

Using `severity < WARNING` cleanly excludes `DEFAULT`, `DEBUG`, `INFO`, and `NOTICE` entries while automatically keeping `WARNING` and all error severities.

## Combining Conditions Safely
Boolean operators (`AND`, `OR`, `NOT`) must be written in **uppercase** in Cloud Logging queries, and parentheses should group compound conditions explicitly:

- `(httpRequest.status = 200 AND httpRequest.requestUrl : "/healthz")` matches only HTTP `200` responses whose request URL contains `/healthz`. Non-200 health check failures (such as `500` or `503`) are **not** matched and therefore remain visible.
- Combining clauses with `OR` ensures both noisy HTTP `200` health checks and low-severity entries (`severity < WARNING`) are excluded in a single rule.

## Operational Best Practices
1. **Preview Filters Before Saving**: Test exclusion queries in **Logs Explorer** first to confirm you are not accidentally matching `ERROR` or audit logs.
2. **Preserve Non-200 Health Checks**: Always scope health check exclusions to `httpRequest.status = 200` so failing readiness or liveness probes are still captured.
3. **Never Exclude Audit Logs Blindly**: Keep Cloud Audit Logs (`cloudaudit.googleapis.com`) intact for security and compliance visibility.
4. **Use the Disabled Toggle During Incidents**: If you temporarily need verbose `DEBUG` or `INFO` telemetry, toggle the exclusion to disabled rather than deleting and recreating it.

# Log Router Sink Filter Routing

## Scenario
An existing Cloud Logging Log Router sink `{{sink_name}}` in project `{{project_id}}` is exporting log telemetry to Cloud Storage bucket `{{bucket_name}}`. However, its current inclusion filter captures noisy informational logs (`INFO` and `NOTICE`), filling the bucket with low-priority records and increasing storage costs.

You need to inspect the existing Log Router sink and update its filter expression so that only `WARNING` and higher-severity events are routed to `{{bucket_name}}`, while noisy `INFO` and lower-severity logs are excluded.

## Requirements
1. Inspect the existing Cloud Logging Log Router sink `{{sink_name}}` in project `{{project_id}}`.
2. Keep the sink enabled and preserve its destination routing to Cloud Storage bucket `{{bucket_name}}`.
3. Update the sink's inclusion filter expression so it matches `WARNING` and higher-severity log entries (`WARNING`, `ERROR`, `CRITICAL`, `ALERT`, `EMERGENCY`) and excludes `INFO` and lower-severity logs (`DEFAULT`, `DEBUG`, `INFO`, `NOTICE`).

## Success Criteria
- Sink `{{sink_name}}` exists in project `{{project_id}}`, is enabled, and routes to `storage.googleapis.com/{{bucket_name}}`.
- The sink inclusion filter restricts routed logs to `WARNING` and higher severities (`severity >= WARNING`) without dropping `WARNING` events or retaining `INFO` logs.
- The sink writer identity retains permission to write log objects into `{{bucket_name}}`.

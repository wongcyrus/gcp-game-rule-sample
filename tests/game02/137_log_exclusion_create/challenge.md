# Cloud Logging Ingestion Exclusion Filter

## Scenario
High-frequency load balancer health checks and routine informational logs in project `{{project_id}}` are inflating your Cloud Logging ingestion volume and storage costs. You need to create an active Cloud Logging exclusion filter that drops noisy HTTP `200` `/healthz` health check logs and low-severity informational messages while preserving `WARNING`, `ERROR`, and higher-severity telemetry for troubleshooting.

## Requirements
1. Create a Cloud Logging exclusion filter named `{{exclusion_name}}` in project `{{project_id}}`.
2. Keep the exclusion filter **enabled** (not disabled).
3. Configure the exclusion filter expression to match:
   - HTTP `200` health check requests to `/healthz`: `(httpRequest.status = 200 AND httpRequest.requestUrl : "/healthz")`, **OR**
   - Low-severity logs below `WARNING`: `severity < WARNING` (suppressing `DEFAULT`, `DEBUG`, `INFO`, and `NOTICE` while retaining `WARNING`, `ERROR`, `CRITICAL`, `ALERT`, and `EMERGENCY` logs).

## Success Criteria
- Cloud Logging exclusion `{{exclusion_name}}` exists in project `{{project_id}}` and is enabled.
- The filter excludes `(httpRequest.status = 200 AND httpRequest.requestUrl : "/healthz") OR severity < WARNING`.
- Error and warning telemetry (`WARNING`, `ERROR`, and above) is retained and not excluded by the filter.

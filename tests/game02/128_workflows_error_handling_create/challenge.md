# Cloud Workflows HTTP Error Handling

## Scenario
Your orchestration pipeline in project `{{project_id}}` integrates with external HTTP services that occasionally return transient server errors or client-side 4xx responses. Rather than allowing an unhandled HTTP failure to crash the entire workflow execution, you must author and deploy a resilient Google Cloud Workflow that wraps outbound HTTP requests in a declarative retry and exception-handling block and returns structured JSON status payloads.

## Requirements
1. Create and deploy a Cloud Workflow named `{{workflow_name}}` in region `{{gcp_region}}`.
2. Accept an input map parameter `args` supporting an optional `url` field (defaulting to a target HTTPS endpoint if omitted), and issue an HTTP `GET` request using `http.get`.
3. Wrap the HTTP call in a `try` / `retry` / `except` block:
   - Configure a `retry` policy using `${http.default_retry_predicate}` with `max_retries: 2` and exponential backoff (`initial_delay: 1`, `max_delay: 4`, `multiplier: 2`).
   - On a `2xx` response, return a JSON object with `"status": "ok"` and `"code"` set to the HTTP status code.
   - On any non-2xx failure caught by `except`, gracefully return a structured failure JSON object containing `"status": "failed"`, `"error_code"` (the HTTP status code, or `0` if unavailable), and a non-empty `"message"` string.

## Success Criteria
- Workflow `{{workflow_name}}` exists in `{{gcp_region}}` with state `ACTIVE`.
- Workflow source implements `http.get` inside a `try` / `retry` / `except` structure using `http.default_retry_predicate`.
- Executing the workflow against a `200` endpoint succeeds and returns `{"status": "ok", "code": 200}`.
- Executing the workflow against a non-2xx endpoint (such as HTTP `400`) completes with execution state `SUCCEEDED` and returns `{"status": "failed", "error_code": 400, "message": "..."}`.

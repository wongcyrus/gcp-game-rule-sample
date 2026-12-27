# Cloud Monitoring Synthetic HTTP Uptime Check

## Scenario
Your platform reliability team needs continuous synthetic probing against a public HTTPS endpoint (`https://example.com/`) to detect outages and unexpected page regressions early. In project `{{project_id}}`, create a Cloud Monitoring synthetic uptime check named `{{uptime_check_name}}` configured with strict polling, timeout, TLS validation, and response-content verification settings.

## Requirements
1. Create a Cloud Monitoring uptime check named `{{uptime_check_name}}` in project `{{project_id}}`.
2. Target the external URL resource (`uptime_url`) with hostname `example.com` and path `/` over **HTTPS** on port `443` using a `GET` request with SSL certificate validation enabled and `2xx` accepted response status codes.
3. Configure the polling interval (**Check frequency**) to **1 minute** (`60s`) and the **Response timeout** to **10 seconds** (`10s`).
4. Add a **Response content matcher** verifying that the response body **contains** the exact string `Example Domain`.

## Success Criteria
- Uptime check `{{uptime_check_name}}` exists in project `{{project_id}}` targeting `example.com` on path `/` over HTTPS (port `443`) with SSL validation enabled and HTTP `GET`.
- Polling period is `60s` (1 minute) and response timeout is `10s`.
- Content matching is configured with `CONTAINS_STRING` (Contains) matching `"Example Domain"`.

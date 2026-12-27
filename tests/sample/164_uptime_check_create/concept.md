# Google Cloud Monitoring Synthetic Uptime Checks

## Overview
Google Cloud Monitoring **Uptime Checks** are globally distributed synthetic probes that periodically send HTTP, HTTPS, or TCP requests to endpoints and verify availability and response integrity. Unlike passive log-based metrics that only record traffic when real users visit your application, synthetic uptime checks actively test your service from multiple geographic regions around the clock—even during low-traffic hours.

## Core Configuration Parameters

1. **Target Resource (`uptime_url` vs. Cloud Resources)**
   - **URL (`uptime_url`)**: Probes any publicly reachable hostname or IP address over HTTP, HTTPS, or TCP.
   - **GCP Resources**: Can directly target App Engine services, Compute Engine instances, Cloud Run services, or load balancer VIPs.
2. **Protocol, Port, and TLS Validation**
   - Choosing **HTTPS** (port `443`) with **SSL certificate validation** ensures probes fail if a certificate expires, has an untrusted chain, or mismatches the hostname—catching TLS misconfigurations before customers do.
3. **Polling Interval (`period`) and Response Timeout (`timeout`)**
   - **Period**: Controls how often each check executes (`60s`, `300s`, `600s`, or `900s`). A `60s` (1-minute) interval provides fast outage detection for critical public endpoints.
   - **Timeout**: Controls how long a probe waits for a complete response (from `1s` up to `60s`). Setting a bounded timeout such as `10s` ensures slow, degraded backends are flagged as unhealthy rather than hanging indefinitely.

## Validating Response Integrity with Content Matchers
An HTTP `200 OK` status code alone does not guarantee an application is healthy—reverse proxies, maintenance pages, or misconfigured CDNs sometimes return `200 OK` with an error message in the body. **Content matchers** inspect the response payload and verify:
- **`CONTAINS_STRING` / `NOT_CONTAINS_STRING`**: Confirms expected text appears (or error text is absent) in the response body.
- **`MATCHES_REGEX` / `NOT_MATCHES_REGEX`**: Validates dynamic responses against regular expressions.
- **`MATCHES_JSON_PATH` / `NOT_MATCHES_JSON_PATH`**: Evaluates structured JSON health-check payloads (such as `$.status == "ok"`).

## Integrating Uptime Checks with Alert Policies
Every uptime check emits time-series metrics such as `monitoring.googleapis.com/uptime_check/check_passed` (a boolean metric indicating whether each probe succeeded from each checker location) and `monitoring.googleapis.com/uptime_check/request_latency`. By attaching a Cloud Monitoring **Alerting Policy** to `check_passed`, teams can automatically open incidents and notify on-call engineers via email, Slack, PagerDuty, or Pub/Sub whenever multiple probe regions fail consecutively.

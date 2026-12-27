# Cloud Scheduler HTTP OIDC Authorization and Retry Policies

## Overview
**Google Cloud Scheduler** is a fully managed enterprise cron service that lets you trigger HTTP/S endpoints, Pub/Sub topics, or App Engine handlers on a recurring schedule. When targeting private or IAM-protected HTTP services such as Cloud Run, Cloud Scheduler secures requests using **OpenID Connect (OIDC)** identity tokens rather than static API keys or unauthenticated public access.

## How OIDC Authorization Works with Cloud Scheduler
When a Cloud Scheduler job is configured with an **OIDC token**:
1. Before dispatching the scheduled HTTP request, Cloud Scheduler instructs Google's authentication service to mint a short-lived signed JWT (ID token) representing a designated **Service Account**.
2. The JWT includes claims such as `iss` (issuer), `email` (the service account email), `aud` (the target audience URL), and `exp` (expiration).
3. Cloud Scheduler attaches this token in the HTTP `Authorization: Bearer <token>` header.
4. The receiving service (such as Cloud Run) verifies the cryptographic signature, checks that the `aud` claim matches its service URL, and checks IAM permissions (for example, `roles/run.invoker`) to confirm the caller service account is authorized.

Using OIDC tokens eliminates shared secrets, enforces least-privilege IAM access, and provides automatic credential rotation.

## Cron Schedules and Timezones
Cloud Scheduler uses standard Unix-cron format (`minute hour day-of-month month day-of-week`):
- `0 * * * *` runs once per hour at minute 0.
- `*/15 * * * *` runs every 15 minutes (`:00`, `:15`, `:30`, `:45`).

Selecting an explicit **IANA timezone** (such as `America/New_York` instead of `Etc/UTC`) ensures jobs aligned with regional business hours automatically adjust for Daylight Saving Time transitions.

## Resilient Retry Configuration
Scheduled HTTP targets can encounter transient network timeouts, cold starts, or downstream rate limits. Cloud Scheduler's **exponential backoff retry policy** controls how failed attempts are retried:

| Parameter | Purpose |
|---|---|
| **Max retry attempts** | Maximum number of retry attempts after an initial failure (`0`–`5`). |
| **Max retry duration** | Total time window allowed for retrying a single failed job run (`0s` means no time cap other than retry count). |
| **Min backoff duration** | Initial wait interval before the first retry. |
| **Max backoff duration** | Upper bound on the wait interval between retries. |
| **Max doublings** | Maximum number of times the retry wait interval doubles before increasing linearly up to the max backoff. |

Tuning these parameters balances fast recovery from brief glitches against avoiding retry storms during extended downstream outages.

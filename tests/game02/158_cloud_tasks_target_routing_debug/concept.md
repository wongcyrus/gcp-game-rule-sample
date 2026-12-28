# Cloud Tasks to Cloud Run Delivery & Target Routing Debug

## Overview
When Google Cloud Tasks dispatches HTTP tasks with OIDC authentication to a Cloud Run service, end-to-end delivery depends on both the **Cloud Tasks queue configuration** (queue state, dispatch rate limits, retry policies, and audit logging) and the **Cloud Run target configuration** (network ingress control and IAM invoker authorization).

## Key Concepts

### 1. Cloud Run Ingress Control for Cloud Tasks
Cloud Tasks delivers HTTP tasks from Google's managed Cloud Tasks dispatch fleet rather than from inside a customer's VPC network:
- **`INGRESS_TRAFFIC_INTERNAL_ONLY` (Internal)**: Blocks requests coming from Cloud Tasks, preventing tasks from reaching the Cloud Run service.
- **`INGRESS_TRAFFIC_ALL` (All)**: Allows Cloud Tasks to reach the Cloud Run HTTPS endpoint while still enforcing IAM authentication (`roles/run.invoker`) when unauthenticated access is disabled.

### 2. Service-Level OIDC IAM Authorization (`roles/run.invoker`)
When a Cloud Tasks HTTP task includes an **OIDC token** signed for a designated service account:
- Cloud Tasks attaches a signed JWT in the `Authorization: Bearer <token>` header.
- Cloud Run verifies the token signature, audience, and whether that service account holds **`roles/run.invoker`** on the target Cloud Run service.
- Granting read-only roles (such as `roles/run.viewer`) is insufficient and results in `403 Forbidden` responses, causing tasks to stall and retry.

### 3. Queue State, Rate Limits, Retries, and Logging
- **Queue State (`RUNNING` vs `PAUSED`)**: A `PAUSED` queue accepts new tasks (`create_task`) but holds them without dispatching until resumed to `RUNNING`.
- **Rate Limits**: `max_dispatches_per_second` and `max_concurrent_dispatches` control throughput and protect downstream receivers from overload.
- **Retry Parameters**: `max_attempts`, `min_backoff`, `max_backoff`, and `max_doublings` govern transient failure recovery.
- **Cloud Logging (`sampling_ratio`)**: Setting the queue's logging sampling ratio to `1.0` captures every task creation and dispatch attempt for troubleshooting.

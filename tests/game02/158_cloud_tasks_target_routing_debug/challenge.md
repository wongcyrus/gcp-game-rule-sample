# Cloud Tasks HTTP Target Delivery & Routing Debug

## Scenario
In project `{{project_id}}`, a Cloud Tasks push queue named `{{queue_name}}` in region `{{gcp_region}}` is failing to deliver OIDC-authenticated HTTP tasks to your private Cloud Run receiver service `{{service_name}}`. Tasks are unable to dispatch and reach the receiver because the queue is paused with throttled limits and disabled logging, while the target Cloud Run service blocks external ingress and denies invocation to service account `{{sa_id}}@{{project_id}}.iam.gserviceaccount.com`.

## Requirements
Diagnose and repair both the Cloud Run target service `{{service_name}}` and the Cloud Tasks queue `{{queue_name}}` in region `{{gcp_region}}`:
1. On Cloud Run service `{{service_name}}`:
   - Set **Ingress control** to **All** (`INGRESS_TRAFFIC_ALL`) so Cloud Tasks can route HTTPS requests to the service.
   - Grant service-level IAM role **Cloud Run Invoker** (`roles/run.invoker`) on `{{service_name}}` to `{{sa_id}}@{{project_id}}.iam.gserviceaccount.com`.
2. On Cloud Tasks queue `{{queue_name}}`:
   - Resume the queue so its state is `RUNNING`.
   - Set **Rate limits** to **Max dispatches per second** = `10` and **Max concurrent dispatches** = `5`.
   - Configure **Retry parameters** to **Max attempts** = `10`, **Min backoff** = `5s`, **Max backoff** = `60s`, and **Max doublings** = `3`.
   - Enable Cloud Logging with **Sampling ratio** = `1.0` (100%).

## Success Criteria
- Cloud Run service `{{service_name}}` in `{{gcp_region}}` is healthy/ready with `INGRESS_TRAFFIC_ALL` ingress and grants `roles/run.invoker` to `{{sa_id}}@{{project_id}}.iam.gserviceaccount.com`.
- Cloud Tasks queue `{{queue_name}}` in `{{gcp_region}}` is `RUNNING` with rate limits (`10` dispatches/sec, `5` concurrent), retry config (`10` max attempts, `5s` min backoff, `60s` max backoff, `3` max doublings), and logging sampling ratio `1.0`.
- OIDC-authenticated probe tasks enqueued into `{{queue_name}}` for `{{service_name}}` dispatch with HTTP 2xx and drain from the queue.

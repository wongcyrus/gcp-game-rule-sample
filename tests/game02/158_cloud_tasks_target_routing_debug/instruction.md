# Cloud Tasks HTTP Target Delivery & Routing Debug

## Diagnosis
In project `{{project_id}}`, Cloud Tasks queue `{{queue_name}}` in region `{{gcp_region}}` cannot deliver OIDC-authenticated tasks to Cloud Run service `{{service_name}}`. Three issues prevent successful routing and delivery:
1. Cloud Run service `{{service_name}}` is restricted to **Internal** ingress (`INGRESS_TRAFFIC_INTERNAL_ONLY`), which blocks HTTP requests from the Cloud Tasks dispatch service.
2. Service account `{{sa_id}}@{{project_id}}.iam.gserviceaccount.com` lacks the **Cloud Run Invoker** (`roles/run.invoker`) role on `{{service_name}}`, causing authenticated OIDC requests to fail with `403 Forbidden`.
3. Cloud Tasks queue `{{queue_name}}` is currently **Paused** with throttled rate limits (`1` dispatch/sec, `1` concurrent), low max retry attempts (`2`), and Cloud Logging disabled (`0.0` sampling ratio).

Follow the Google Cloud Console steps below to fix the Cloud Run target permissions and ingress, update the queue configuration, and resume task delivery.

## Step-by-Step Guide (Google Cloud Console)

1. **Grant Cloud Run Invoker Permission to the OIDC Service Account**
   - Sign in to the Google Cloud Console and confirm project `{{project_id}}` is selected in the top project switcher.
   - Open the navigation menu (**☰**), search for **Cloud Run**, and select **Cloud Run**.
   - On the **Services** list page, select the checkbox next to `{{service_name}}` (in region `{{gcp_region}}`) and click **Show Info Panel** in the top right (or open the **Permissions** tab).
   - Click **Add principal**.
   - In **New principals**, enter `{{sa_id}}@{{project_id}}.iam.gserviceaccount.com`.
   - Under **Select a role**, choose **Cloud Run** > **Cloud Run Invoker** (`roles/run.invoker`).
   - Click **Save**.

2. **Allow Cloud Tasks Ingress on the Cloud Run Service**
   - On the **Cloud Run** > **Services** page, click the service name `{{service_name}}`.
   - Open the **Networking** tab.
   - Under **Ingress control**, select **All** (to allow HTTPS requests from Cloud Tasks while still requiring IAM authentication).
   - Click **Save** at the bottom of the **Networking** tab and wait for the service status to show a green check mark.

3. **Update Cloud Tasks Queue Rate Limits, Retry Policy, and Logging**
   - Open the navigation menu (**☰**), search for **Cloud Tasks**, and select **Cloud Tasks** (**Queues**).
   - Click the queue named `{{queue_name}}` in location `{{gcp_region}}`.
   - Click **Edit queue** (or **Edit**) at the top of the queue details page and configure:
     - **Rate limits**:
       - **Max dispatches per second**: `10`
       - **Max concurrent dispatches**: `5`
     - **Retry parameters**:
       - **Max attempts**: `10`
       - **Min backoff**: `5s`
       - **Max backoff**: `60s`
       - **Max doublings**: `3`
     - **Logs** (Stackdriver / Cloud Logging):
       - Enable logging and set **Sampling ratio** to `1.0` (or `100%`).
   - Click **Save**.

4. **Resume the Cloud Tasks Queue**
   - On the `{{queue_name}}` queue details page (or from the **Cloud Tasks** > **Queues** list), click **Resume queue** so the queue transitions from **Paused** to **Running**.

## Verify Before Submitting

1. **Confirm Cloud Run Service Ingress and Permissions**
   - In **Cloud Run** > `{{service_name}}`, confirm the service is healthy, **Networking** > **Ingress control** is set to **All**, and the **Permissions** panel lists `{{sa_id}}@{{project_id}}.iam.gserviceaccount.com` with role **Cloud Run Invoker**.

2. **Confirm Cloud Tasks Queue Configuration and Delivery**
   - In **Cloud Tasks** > **Queues** > `{{queue_name}}` (`{{gcp_region}}`), confirm status is **Running**.
   - Under **Configuration**, verify rate limits (`10` dispatches/sec, `5` concurrent), retry parameters (`10` max attempts, `5s` min backoff, `60s` max backoff, `3` max doublings), and log sampling ratio (`1.0`).
   - Check the **Tasks** tab to confirm no tasks remain stuck in retry errors.

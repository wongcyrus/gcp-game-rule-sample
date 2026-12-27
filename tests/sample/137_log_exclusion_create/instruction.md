# Cloud Logging Ingestion Exclusion Filter

## Overview
In this task, you will create an enabled Cloud Logging exclusion filter named `{{exclusion_name}}` in project `{{project_id}}`. The exclusion filter uses Cloud Logging query syntax to discard high-volume HTTP `200` `/healthz` health check entries and low-severity logs (`severity < WARNING`) before ingestion while keeping `WARNING`, `ERROR`, and higher-severity telemetry intact.

## Step-by-Step Guide (Google Cloud Console)

1. **Open Logs Router in the Google Cloud Console**
   - Sign in to the Google Cloud Console and verify that project `{{project_id}}` is selected in the top project switcher.
   - Open the navigation menu (**☰**) and navigate to **Logging** > **Logs Router** (or search for **Logs Router** in the top search bar).

2. **Open Exclusion Filter Creation**
   - On the **Logs Router** page, locate the **`_Default`** log sink (which routes logs to `_Default` Cloud Logging storage).
   - Click the **More actions** (**⋮**) button on the **`_Default`** sink row and select **Edit sink** (or open the **Exclusions** tab if displayed in your Console view and click **Create exclusion**).
   - Scroll to the **Choose logs to filter out of sink** section and click **Add exclusion**.

3. **Configure the Exclusion Filter Details**
   - In **Exclusion filter name**, enter `{{exclusion_name}}`.
   - In **Description** (optional), enter a short note such as `Exclude HTTP 200 health checks and low-severity logs`.
   - In **Exclusion filter**, enter the following filter expression:
     `(httpRequest.status = 200 AND httpRequest.requestUrl : "/healthz") OR severity < WARNING`
   - Ensure the **Disable exclusion filter** toggle is **unchecked** (disabled/off) so the exclusion rule is active.

4. **Save the Exclusion Rule**
   - Click **Done** (if adding inside the sink editor) and then click **Update sink** (or **Create exclusion**) to save `{{exclusion_name}}`.

## Verify Before Submitting

1. **Confirm Exclusion Status**
   - In **Logging** > **Logs Router**, inspect the **`_Default`** sink details (or the **Exclusions** list) and verify that `{{exclusion_name}}` is listed and **Enabled** (not disabled).

2. **Verify the Exclusion Filter Expression**
   - Confirm the filter expression for `{{exclusion_name}}` is set to `(httpRequest.status = 200 AND httpRequest.requestUrl : "/healthz") OR severity < WARNING` and does not match `WARNING`, `ERROR`, or higher-severity logs.

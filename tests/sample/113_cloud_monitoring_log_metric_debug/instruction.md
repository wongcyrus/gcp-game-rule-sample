# Cloud Monitoring Log-Based Metric Debug

## Diagnosis
Log-based counter metric `{{metric_name}}` in project `{{project_id}}` is currently configured with a filter that targets `severity="DEBUG"` instead of `severity="ERROR"` on log `projects/{{project_id}}/logs/{{log_name}}`. Because the application writes critical failure records at `ERROR` severity, the counter metric never matches incoming application error logs and reports zero data points to Cloud Monitoring.

## Step-by-Step Guide (Google Cloud Console)

1. **Inspect the Log-Based Metric in Cloud Logging**
   - Sign in to the Google Cloud Console and confirm project `{{project_id}}` is selected in the top project switcher.
   - Open the navigation menu (**☰**) and navigate to **Logging** > **Log-based Metrics** (or search for **Log-based Metrics** in the top search bar).
   - Scroll to the **User-defined Metrics** table and locate `{{metric_name}}`.
   - Click the three-dot menu (**⋮**) on the right side of the `{{metric_name}}` row and select **Edit metric**.

2. **Correct the Severity Filter Expression**
   - In the **Edit log-based metric** panel, verify **Metric type** is set to **Counter** (`DELTA` / `INT64`).
   - Under **Filter selection**, inspect the existing filter expression:
     `logName="projects/{{project_id}}/logs/{{log_name}}" AND severity="DEBUG"`
   - Replace `severity="DEBUG"` with `severity="ERROR"` (or `severity>=ERROR`) so the filter reads:
     `logName="projects/{{project_id}}/logs/{{log_name}}" AND severity="ERROR"`
   - Click **Preview logs** if you want to verify the filter syntax in Logs Explorer, and keep the `logName="projects/{{project_id}}/logs/{{log_name}}"` clause so the metric stays scoped to your application log.

3. **Save the Updated Metric Definition**
   - Click **Update metric** at the bottom of the **Edit log-based metric** panel.
   - Wait a few seconds for the **User-defined Metrics** list to refresh with the updated filter.

## Verify Before Submitting

1. **Confirm Metric Type and Filter in Cloud Logging**
   - On **Logging** > **Log-based Metrics** > **User-defined Metrics**, confirm `{{metric_name}}` shows **Type** as **Counter** and displays the filter `logName="projects/{{project_id}}/logs/{{log_name}}" AND severity="ERROR"`.

2. **Confirm Cloud Monitoring Metric Availability**
   - Click the three-dot menu (**⋮**) next to `{{metric_name}}` and select **View in Metrics Explorer** (which opens **Monitoring** > **Metrics Explorer** for `logging.googleapis.com/user/{{metric_name}}`).
   - Confirm the metric loads in Metrics Explorer without filter errors so incoming `ERROR` logs from `{{log_name}}` are counted automatically.

# Cloud Monitoring Metric Threshold Alerting

## Diagnosis
Alert policy `{{policy_display_name}}` in project `{{project_id}}` is currently enabled, but its metric threshold condition `{{condition_display_name}}` is misconfigured:
- The comparison operator is inverted (**Below threshold** instead of **Above threshold**), so the policy fires when Compute Engine CPU utilization is *under* 80% rather than *over* 80%.
- The evaluation duration (**Retest window**) is set to **1 min** (`60s`) instead of **5 min** (`300s`), which does not filter out brief CPU spikes.

## Step-by-Step Guide (Google Cloud Console)

1. **Open the Cloud Monitoring Alert Policy**
   - Sign in to the Google Cloud Console and confirm that project `{{project_id}}` is selected in the top project switcher.
   - Open the navigation menu (**☰**) and go to **Monitoring** > **Alerting** (or search for **Alerting** in the top search bar).
   - Under **Policies**, locate and click `{{policy_display_name}}` to open the **Policy details** page.
   - Click **Edit** at the top of the page to modify the alert policy.

2. **Fix the Condition Threshold Operator and Duration**
   - In the **Conditions** section, locate condition `{{condition_display_name}}` and expand or click **Edit** on it.
   - Verify the target metric is **VM Instance** (`gce_instance`) > **CPU utilization** (`compute.googleapis.com/instance/cpu/utilization`).
   - Under **Transform data** (or **Data alignment**), confirm:
     - **Rolling window** (alignment period) is `1 min` (`60s`).
     - **Rolling window function** (per-series aligner) is **Mean**.
     - **Time series aggregation** (cross-series reducer) is **Mean**.
   - Under **Configure alert trigger**, update the condition parameters:
     - **Condition trigger**: **Any time series violates** (or trigger count `1`).
     - **Threshold position**: Change from **Below threshold** to **Above threshold** (greater than `>`).
     - **Threshold value**: Confirm it is `80` `%` (which corresponds to `0.8` in the underlying metric ratio).
     - **Retest window** (evaluation duration): Change from `1 min` to `5 min`.
   - Click **Next** to review the remaining policy settings.

3. **Confirm Combiner, Runbook Documentation, and Save**
   - Under **Combine conditions** (if shown), keep **Any condition is met (OR)** selected.
   - Under **Notifications and name**, confirm the policy name remains `{{policy_display_name}}` and verify the **Documentation** runbook text is still present.
   - Confirm the policy toggle is **Enabled** and click **Save Policy**.

## Verify Before Submitting

1. **Review the Updated Policy Summary**
   - Return to **Monitoring** > **Alerting** > **Policies** and click `{{policy_display_name}}`.
   - Confirm the policy status shows **Enabled** and the **Documentation** section displays the runbook text.

2. **Confirm Condition `{{condition_display_name}}` Details**
   - Check the **Conditions** summary card on `{{policy_display_name}}` and verify it states that `compute.googleapis.com/instance/cpu/utilization` is **above** `80%` (`0.8`) for **5 minutes** with **Mean** alignment (`1 min`) and **Mean** cross-series reduction.

# Cloud Monitoring Metric Threshold Alerting

## Scenario
Your operations team relies on the Cloud Monitoring alert policy `{{policy_display_name}}` in project `{{project_id}}` to detect sustained high CPU utilization across Compute Engine VM instances (`gce_instance`). However, the pre-created policy condition `{{condition_display_name}}` was misconfigured during setup with an inverted comparison operator and an overly short evaluation duration, causing false alerts whenever CPU usage is normal. You must inspect the existing alert policy and update its threshold condition to match your team's observability standards.

## Requirements
1. Inspect the pre-created Cloud Monitoring alert policy `{{policy_display_name}}` in project `{{project_id}}`.
2. Update condition `{{condition_display_name}}` (targeting metric `compute.googleapis.com/instance/cpu/utilization` on resource `gce_instance`) so it triggers when CPU utilization **exceeds 80%** (`> 80%`, i.e., `0.8`).
3. Set the continuous evaluation duration (**Retest window**) to **5 minutes** (`300s`).
4. Keep the alert policy enabled, preserve the **Mean** alignment (`60s` alignment period) and **Mean** cross-series reducer, keep the condition combiner as **OR** with a trigger count of **1**, and retain the policy's documentation runbook.

## Success Criteria
- Alert policy `{{policy_display_name}}` exists in project `{{project_id}}` and is **Enabled** with a non-empty documentation runbook.
- Condition `{{condition_display_name}}` monitors `compute.googleapis.com/instance/cpu/utilization` on `gce_instance` using **Above threshold** (`>` / greater than) at **80%** (`0.8`) for a **5-minute** (`300s`) evaluation duration.
- Alignment remains **Mean** over a **1-minute** (`60s`) window with a **Mean** cross-series reducer and trigger count of **1**.

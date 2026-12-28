# Google Cloud Monitoring Metric Threshold Alerting

## Overview
Google Cloud Monitoring **Alerting Policies** continuously evaluate time-series metrics against conditions you define and create incidents or send notifications when systems behave unexpectedly. A **metric threshold condition** compares a monitored metric stream against a static numeric boundary over a configured evaluation window.

## Anatomy of a Metric Threshold Condition
A metric threshold condition consists of four core components:

1. **Metric & Resource Filter**: Selects which time series to monitor—for example, Compute Engine VM CPU utilization (`compute.googleapis.com/instance/cpu/utilization`) on resource type `gce_instance`.
2. **Comparison Operator & Threshold Value**: Defines what constitutes a violation:
   - **Above threshold (`>`)**: Fires when the metric exceeds the target value (e.g., CPU utilization above `0.8`, or 80%).
   - **Below threshold (`<`)**: Fires when the metric drops below the target value (commonly used for throughput or availability drops).
   - **Note on Ratio Metrics**: Metrics with percentage-ratio units such as `compute.googleapis.com/instance/cpu/utilization` store values between `0.0` and `1.0` in the Cloud Monitoring API (`0.8` = 80%), while the Cloud Console displays and accepts percentage values (`80%`).
3. **Evaluation Duration (Retest Window)**: Specifies how long the metric must continuously violate the threshold before an incident opens. Setting a 5-minute (`300s`) duration prevents transient startup or batch-job spikes from paging on-call engineers, whereas a 1-minute (`60s`) window is much more sensitive to brief bursts.
4. **Trigger Criteria**: Controls how many time series must violate the condition simultaneously (for example, `count = 1` triggers as soon as any matching series violates the threshold).

## Data Alignment and Cross-Series Reducers
Raw metric samples arrive at irregular intervals and across many individual resources. Cloud Monitoring normalizes them in two stages before evaluating the threshold:

- **Per-Series Alignment (`alignment_period` + `per_series_aligner`)**: Buckets each individual time series into fixed intervals (such as `60s`) and summarizes points within each bucket (for example, `ALIGN_MEAN` calculates the average value during each 1-minute window).
- **Cross-Series Reduction (`cross_series_reducer`)**: Combines multiple aligned time series into one or more grouped streams using an aggregation function such as `REDUCE_MEAN` (mean across series), `REDUCE_MAX`, or `REDUCE_PERCENTILE_95`.

Choosing the right aligner and reducer prevents single noisy samples from triggering false positives while preserving visibility into sustained resource saturation.

## Condition Combiners and Documentation Runbooks
- **Combiners (`OR` / `AND`)**: When an alert policy contains multiple conditions, `OR` triggers an incident if any condition is met, whereas `AND` requires all conditions to be violated simultaneously.
- **Documentation Runbooks**: Every alert policy can attach Markdown documentation that is embedded directly in alert notifications and incident pages. Clear runbooks tell responders *why* the alert matters, *which* dashboards or logs to inspect first, and *what* remediation steps (such as autoscaling or rightsizing) to take immediately.

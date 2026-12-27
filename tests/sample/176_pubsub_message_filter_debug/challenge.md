# Pub/Sub Subscription Message Filtering Debug

## Scenario
Your alerting pipeline in project `{{project_id}}` publishes application events to Pub/Sub topic `{{topic_name}}`. Pull subscription `{{subscription_name}}` is supposed to selectively ingest only messages whose `severity` attribute is `"CRITICAL"` so downstream responders can process high-priority incidents without noise. However, critical alert messages published to `{{topic_name}}` are being silently discarded instead of arriving on `{{subscription_name}}`.

## Requirements
1. Inspect Pub/Sub pull subscription `{{subscription_name}}` (attached to topic `{{topic_name}}`) in project `{{project_id}}` and diagnose why messages with attribute `severity="CRITICAL"` are not delivered.
2. Correct the message filter on `{{subscription_name}}` so it matches messages where `attributes.severity` equals `"CRITICAL"` (exact case-sensitive match).
3. Keep `{{subscription_name}}` configured as a **Pull** subscription attached to topic `{{topic_name}}` with the same Subscription ID.

## Success Criteria
- Pull subscription `{{subscription_name}}` exists in project `{{project_id}}` and is attached to topic `{{topic_name}}`.
- The **Subscription filter** on `{{subscription_name}}` is configured as `attributes.severity = "CRITICAL"`.
- Publishing messages to `{{topic_name}}` delivers events with `severity="CRITICAL"` to `{{subscription_name}}` while automatically filtering out non-matching events (such as `severity="INFO"` or `severity="critical"`).

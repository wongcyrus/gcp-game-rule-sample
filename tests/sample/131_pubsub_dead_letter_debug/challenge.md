# Pub/Sub Dead-Letter Topic Routing Debug

## Scenario
Your event pipeline in project `{{project_id}}` publishes messages to topic `{{topic_name}}`, which delivers them through subscription `{{subscription_name}}`. When subscribers repeatedly fail to acknowledge a poison message, `{{subscription_name}}` is expected to forward undeliverable messages to the designated dead-letter topic `{{dlq_topic_name}}` (monitored by subscription `{{dlq_subscription_name}}`) after `5` delivery attempts. However, messages are not arriving in `{{dlq_subscription_name}}` on schedule because `{{subscription_name}}`'s dead-letter policy currently routes to `{{legacy_topic_name}}` and specifies an out-of-range delivery attempt limit.

## Requirements
1. Inspect Pub/Sub subscription `{{subscription_name}}` (attached to `{{topic_name}}`) in project `{{project_id}}` and diagnose its dead-letter policy configuration errors.
2. Update `{{subscription_name}}` so its dead-letter topic points to `{{dlq_topic_name}}` instead of `{{legacy_topic_name}}`.
3. Set the maximum delivery attempts on `{{subscription_name}}` to `5` (the required pipeline retry limit within Pub/Sub's valid `5`–`100` range).
4. Ensure `{{dlq_subscription_name}}` remains attached to `{{dlq_topic_name}}` and receives dead-lettered messages.

## Success Criteria
- Subscription `{{subscription_name}}` remains attached to primary topic `{{topic_name}}`.
- The dead-letter policy on `{{subscription_name}}` references dead-letter topic `{{dlq_topic_name}}` (`projects/{{project_id}}/topics/{{dlq_topic_name}}`).
- `max_delivery_attempts` on `{{subscription_name}}` is set to `5`.
- Undeliverable test messages published to `{{topic_name}}` and negatively acknowledged `5` times on `{{subscription_name}}` are routed to `{{dlq_topic_name}}` and become pullable from `{{dlq_subscription_name}}`.

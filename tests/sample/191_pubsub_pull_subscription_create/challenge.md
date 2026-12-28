# Pub/Sub Topic and Pull Subscription

## Scenario

Your team needs a foundational Google Cloud Pub/Sub messaging channel in project `{{project_id}}` for asynchronous event ingestion. Provision a new Pub/Sub topic and attach a standard pull subscription so downstream worker applications can retrieve messages on demand.

## Target Configuration

Create the following Pub/Sub resources in project `{{project_id}}`:

- **Project**: `{{project_id}}`
- **Topic ID**: `{{topic_name}}`
- **Subscription ID**: `{{subscription_name}}`
- **Attached topic**: `{{topic_name}}`
- **Delivery type**: Pull

## Success Criteria

Your submission passes when all of the following are verified:

1. Pub/Sub topic `{{topic_name}}` exists in project `{{project_id}}`.
2. Pub/Sub subscription `{{subscription_name}}` exists in project `{{project_id}}`.
3. Subscription `{{subscription_name}}` is attached to topic `{{topic_name}}`.
4. Subscription `{{subscription_name}}` uses the **Pull** delivery type.

# Pub/Sub Avro Schema Validation

## Scenario
Your platform team is standardizing event payloads across order-processing microservices in project `{{project_id}}`. To prevent malformed events from entering downstream pipelines, you must enforce a strict Apache Avro data contract at publish time using Google Cloud Pub/Sub.

## Requirements
1. Create an **Avro** schema named `{{schema_id}}` defining a record named `OrderEvent` with the following fields:
   - `order_id` (`string`)
   - `amount` (`double`)
   - `currency` (`string`)
2. Create a Pub/Sub topic named `{{topic_name}}` and attach schema `{{schema_id}}` to it.
3. Enforce **JSON** message encoding on the topic's schema settings.

## Success Criteria
- Schema `{{schema_id}}` exists in Google Cloud Pub/Sub with type `AVRO` and the `OrderEvent` record definition containing `order_id` (`string`), `amount` (`double`), and `currency` (`string`).
- Topic `{{topic_name}}` is bound to schema `{{schema_id}}` with `JSON` encoding enforcement enabled.
- Valid JSON messages matching the `OrderEvent` schema publish successfully, while non-conforming JSON payloads are rejected by Pub/Sub.

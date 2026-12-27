# Google Cloud Pub/Sub Dead-Letter Topics

## Overview
In asynchronous messaging systems, individual messages can sometimes fail processing repeatedly—due to malformed payloads, schema mismatches, downstream outages, or application bugs. Without a mechanism to isolate these "poison pill" messages, a subscription keeps redelivering them indefinitely, wasting worker capacity and causing head-of-line delays.

Google Cloud Pub/Sub solves this with **dead-letter topics** (also called dead-letter queues or DLQs). When dead-lettering is enabled on a subscription, Pub/Sub tracks the number of delivery attempts for each message. Once a message reaches the configured `max_delivery_attempts` threshold without being acknowledged, Pub/Sub stops redelivering it on the primary subscription and forwards it to a separate dead-letter topic for inspection, alerting, or replay.

## How Dead-Letter Routing Works
1. **Delivery Attempt Tracking**: Whenever a subscription has a dead-letter policy attached, Pub/Sub includes a `delivery_attempt` counter on each delivered message (starting at `1` on initial delivery).
2. **Threshold Evaluation**: If a subscriber negatively acknowledges (`nack`) the message or lets its acknowledgment deadline expire, Pub/Sub increments the attempt counter and schedules a redelivery.
3. **Dead-Letter Forwarding**: When delivery attempts reach the configured limit (which Pub/Sub enforces between **5** and **100** attempts), Pub/Sub publishes the message to the configured `dead_letter_topic` and automatically acknowledges it on the source subscription so normal message flow continues.
4. **Metadata Enrichment**: Pub/Sub attaches attributes (such as `CloudPubSubDeadLetterSourceSubscription`, `CloudPubSubDeadLetterSourceTopic`, and `CloudPubSubDeadLetterSourceDeliveryCount`) to forwarded messages so operators can trace where each failed message originated.

## Required IAM Permissions for the Pub/Sub Service Agent
Dead-letter forwarding is performed asynchronously by Google Cloud's managed Pub/Sub service agent (`service-<PROJECT_NUMBER>@gcp-sa-pubsub.iam.gserviceaccount.com`). For forwarding to succeed at runtime:
- The service agent needs **`roles/pubsub.publisher`** on the **dead-letter topic** to write failed messages there.
- The service agent needs **`roles/pubsub.subscriber`** on the **source subscription** so it can acknowledge and remove forwarded messages from the primary backlog.

If either permission is missing, or if the dead-letter topic path points to an unintended or non-existent topic, Pub/Sub cannot isolate failing messages and continues redelivering them until message retention expires.

## Best Practices
- **Attach a Dedicated Subscription to the Dead-Letter Topic**: Topics do not retain unsubscribed messages by default unless topic retention is enabled. Always attach at least one pull or push subscription to the dead-letter topic so dead-lettered messages are captured for debugging or replay.
- **Choose an Appropriate Delivery Attempt Limit**: Keep `max_delivery_attempts` low enough (e.g., `5`–`10`) to isolate poison messages promptly, while giving transient downstream errors enough retries when combined with an exponential backoff retry policy.
- **Monitor Dead-Letter Volume**: Alert on `pubsub.googleapis.com/subscription/num_undelivered_messages` on the dead-letter subscription to catch poison messages or broken consumers early.

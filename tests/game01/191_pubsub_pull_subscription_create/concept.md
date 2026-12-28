# Pub/Sub Topics and Pull Subscriptions

Google Cloud Pub/Sub is a fully managed, asynchronous messaging service that decouples services that produce events (**publishers**) from services that process events (**subscribers**).

## Topics

A **topic** is a named resource to which publishers send messages. Publishers do not need to know which downstream consumers exist or whether they are currently online. Multiple independent applications can subscribe to the same topic without interfering with one another.

## Subscriptions

A **subscription** is a named resource representing the stream of messages from a single, specific topic to be delivered to a subscribing application. Each subscription attached to a topic receives its own copy of every message published to that topic after the subscription is created.

### Delivery Types

Pub/Sub supports several delivery mechanisms for subscriptions:

- **Pull**: The subscribing application initiates requests to the Pub/Sub service to retrieve messages (either via synchronous pull or high-throughput streaming pull). Pull is ideal when consumers run behind firewalls, control their own processing pace, or process messages in batches.
- **Push**: Pub/Sub initiates HTTPS POST requests to a configured webhook endpoint URL whenever messages arrive.
- **Export (BigQuery / Cloud Storage)**: Pub/Sub writes messages directly into a BigQuery table or Cloud Storage bucket without custom subscriber code.

## Message Acknowledgement in Pull Mode

When a subscriber pulls a message, Pub/Sub starts an **acknowledgement deadline** timer (10 seconds by default). The subscriber must send an acknowledgement (`ack`) before the deadline expires to remove the message from the subscription; otherwise, Pub/Sub redelivers the message so transient worker failures do not cause data loss.

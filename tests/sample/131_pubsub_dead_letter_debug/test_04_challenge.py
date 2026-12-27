"""Challenge phase: publish a test message and nack it across 5 delivery attempts."""
import time

from google.api_core.exceptions import DeadlineExceeded, ServiceUnavailable
from google.cloud import pubsub_v1


def test_challenge(json_input):
    project_id = json_input["project_id"]
    topic_name = json_input["topic_name"]
    subscription_name = json_input["subscription_name"]
    creds = json_input.get("credentials")

    publisher = pubsub_v1.PublisherClient(credentials=creds)
    subscriber = pubsub_v1.SubscriberClient(credentials=creds)

    topic_path = publisher.topic_path(project_id, topic_name)
    sub_path = subscriber.subscription_path(project_id, subscription_name)

    future = publisher.publish(
        topic_path,
        b"dlq-probe-event",
        probe="dead-letter-routing-test",
    )
    future.result(timeout=30)

    nack_count = 0
    max_attempt = 0
    deadline = time.time() + 90
    while time.time() < deadline:
        try:
            response = subscriber.pull(
                request={"subscription": sub_path, "max_messages": 10},
                timeout=5.0,
            )
        except (DeadlineExceeded, ServiceUnavailable):
            continue

        if not response.received_messages:
            time.sleep(0.5)
            continue

        ack_ids = [msg.ack_id for msg in response.received_messages]
        subscriber.modify_ack_deadline(
            request={
                "subscription": sub_path,
                "ack_ids": ack_ids,
                "ack_deadline_seconds": 0,
            }
        )

        probe_msgs = [
            msg
            for msg in response.received_messages
            if msg.message.attributes.get("probe") == "dead-letter-routing-test"
        ]
        if probe_msgs:
            nack_count += len(probe_msgs)
            max_attempt = max(max_attempt, *(msg.delivery_attempt for msg in probe_msgs))
        else:
            nack_count += len(ack_ids)

        if max_attempt >= 5 or (max_attempt == 0 and nack_count >= 5):
            break

        time.sleep(0.5)

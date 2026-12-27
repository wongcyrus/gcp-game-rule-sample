"""Check phase: verify dead-letter policy configuration and live dead-letter routing."""
import time

from google.api_core.exceptions import DeadlineExceeded, ServiceUnavailable
from google.cloud import pubsub_v1

from helper.gcp_tf_helper import retry_on_gcp_propagation


def _pull_dlq_probe(subscriber, dlq_sub_path: str, timeout: float = 5.0) -> list[str]:
    try:
        dlq_response = subscriber.pull(
            request={"subscription": dlq_sub_path, "max_messages": 10},
            timeout=timeout,
        )
    except (DeadlineExceeded, ServiceUnavailable):
        return []

    matched_ack_ids = []
    if dlq_response and dlq_response.received_messages:
        for msg in dlq_response.received_messages:
            if (
                msg.message.data == b"dlq-probe-event"
                or msg.message.attributes.get("probe") == "dead-letter-routing-test"
            ):
                matched_ack_ids.append(msg.ack_id)
    return matched_ack_ids


def _nack_main_sub_probes(subscriber, main_sub_path: str, timeout: float = 5.0) -> tuple[int, int]:
    try:
        response = subscriber.pull(
            request={"subscription": main_sub_path, "max_messages": 10},
            timeout=timeout,
        )
    except (DeadlineExceeded, ServiceUnavailable):
        return 0, 0

    if not response.received_messages:
        return 0, 0

    ack_ids = [msg.ack_id for msg in response.received_messages]
    subscriber.modify_ack_deadline(
        request={
            "subscription": main_sub_path,
            "ack_ids": ack_ids,
            "ack_deadline_seconds": 0,
        }
    )
    probe_msgs = [
        msg
        for msg in response.received_messages
        if msg.message.attributes.get("probe") == "dead-letter-routing-test"
        or msg.message.data == b"dlq-probe-event"
    ]
    max_attempt = max((msg.delivery_attempt for msg in probe_msgs), default=0)
    return len(probe_msgs), max_attempt


def test_check(json_input):
    project_id = json_input["project_id"]
    topic_name = json_input["topic_name"]
    subscription_name = json_input["subscription_name"]
    dlq_topic_name = json_input["dlq_topic_name"]
    dlq_subscription_name = json_input["dlq_subscription_name"]
    creds = json_input.get("credentials")

    publisher = pubsub_v1.PublisherClient(credentials=creds)
    subscriber = pubsub_v1.SubscriberClient(credentials=creds)

    main_topic_path = publisher.topic_path(project_id, topic_name)
    dlq_topic_path = publisher.topic_path(project_id, dlq_topic_name)
    main_sub_path = subscriber.subscription_path(project_id, subscription_name)
    dlq_sub_path = subscriber.subscription_path(project_id, dlq_subscription_name)

    def _verify_config_and_iam():
        sub = subscriber.get_subscription(request={"subscription": main_sub_path})
        assert sub.topic == main_topic_path, (
            f"Expected subscription {subscription_name} to attach to topic "
            f"{main_topic_path!r}, got {sub.topic!r}"
        )

        assert sub.dead_letter_policy and sub.dead_letter_policy.dead_letter_topic, (
            f"Expected subscription {subscription_name} to have an active dead_letter_policy"
        )
        assert sub.dead_letter_policy.dead_letter_topic == dlq_topic_path, (
            f"Expected dead_letter_topic {dlq_topic_path!r}, "
            f"got {sub.dead_letter_policy.dead_letter_topic!r}"
        )
        assert 5 <= sub.dead_letter_policy.max_delivery_attempts <= 100, (
            f"Expected max_delivery_attempts within [5, 100], "
            f"got {sub.dead_letter_policy.max_delivery_attempts}"
        )
        assert sub.dead_letter_policy.max_delivery_attempts == 5, (
            f"Expected max_delivery_attempts to be 5, "
            f"got {sub.dead_letter_policy.max_delivery_attempts}"
        )

        dlq_sub = subscriber.get_subscription(request={"subscription": dlq_sub_path})
        assert dlq_sub.topic == dlq_topic_path, (
            f"Expected dead-letter subscription {dlq_subscription_name} to attach to "
            f"{dlq_topic_path!r}, got {dlq_sub.topic!r}"
        )

        topic_policy = publisher.get_iam_policy(request={"resource": dlq_topic_path})
        has_dlq_publisher = any(
            binding.role == "roles/pubsub.publisher"
            and any(
                m.startswith("serviceAccount:service-")
                and m.endswith("@gcp-sa-pubsub.iam.gserviceaccount.com")
                for m in binding.members
            )
            for binding in topic_policy.bindings
        )
        assert has_dlq_publisher, (
            f"Expected Pub/Sub service agent to hold roles/pubsub.publisher on {dlq_topic_name}"
        )

        sub_policy = subscriber.get_iam_policy(request={"resource": main_sub_path})
        has_sub_reader = any(
            binding.role == "roles/pubsub.subscriber"
            and any(
                m.startswith("serviceAccount:service-")
                and m.endswith("@gcp-sa-pubsub.iam.gserviceaccount.com")
                for m in binding.members
            )
            for binding in sub_policy.bindings
        )
        assert has_sub_reader, (
            f"Expected Pub/Sub service agent to hold roles/pubsub.subscriber on {subscription_name}"
        )

    retry_on_gcp_propagation(_verify_config_and_iam, retry_assertions=True)

    # First check if challenge already routed a probe message to the DLQ subscription.
    matched_ack_ids = _pull_dlq_probe(subscriber, dlq_sub_path, timeout=5.0)
    if not matched_ack_ids:
        # Drain/nack any remaining probe messages on main_sub, or publish a fresh probe if needed.
        nacked, max_attempt = _nack_main_sub_probes(subscriber, main_sub_path, timeout=3.0)
        if nacked == 0:
            # Give DLQ forwarding one quick check before publishing a fresh probe.
            matched_ack_ids = _pull_dlq_probe(subscriber, dlq_sub_path, timeout=5.0)
            if not matched_ack_ids:
                future = publisher.publish(
                    main_topic_path,
                    b"dlq-probe-event",
                    probe="dead-letter-routing-test",
                )
                future.result(timeout=30)

        if not matched_ack_ids:
            deadline = time.time() + 90
            while time.time() < deadline:
                matched_ack_ids = _pull_dlq_probe(subscriber, dlq_sub_path, timeout=3.0)
                if matched_ack_ids:
                    break
                _, attempt = _nack_main_sub_probes(subscriber, main_sub_path, timeout=4.0)
                max_attempt = max(max_attempt, attempt)
                time.sleep(0.5)

    assert matched_ack_ids, (
        f"Expected undeliverable probe message to be routed into dead-letter "
        f"subscription {dlq_subscription_name}"
    )

    subscriber.acknowledge(
        request={"subscription": dlq_sub_path, "ack_ids": matched_ack_ids}
    )

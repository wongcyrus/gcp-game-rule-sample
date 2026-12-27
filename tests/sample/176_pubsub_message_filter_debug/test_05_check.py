"""Check phase: verify Pub/Sub subscription filter configuration and live message routing."""
import re
import time
import uuid

from google.api_core.exceptions import DeadlineExceeded, ServiceUnavailable
from google.cloud import pubsub_v1

from helper.gcp_tf_helper import retry_on_gcp_propagation

_EXPECTED_FILTER_RE = re.compile(r'^\s*attributes\.severity\s*=\s*"CRITICAL"\s*$')


def _pull_once(subscriber, sub_path: str, timeout: float = 5.0):
    try:
        response = subscriber.pull(
            request={"subscription": sub_path, "max_messages": 20},
            timeout=timeout,
        )
        return list(response.received_messages or [])
    except (DeadlineExceeded, ServiceUnavailable):
        return []


def test_check(json_input):
    project_id = json_input["project_id"]
    topic_name = json_input["topic_name"]
    subscription_name = json_input["subscription_name"]
    creds = json_input.get("credentials")

    publisher = pubsub_v1.PublisherClient(credentials=creds)
    subscriber = pubsub_v1.SubscriberClient(credentials=creds)

    topic_path = publisher.topic_path(project_id, topic_name)
    sub_path = subscriber.subscription_path(project_id, subscription_name)

    def _verify_subscription_config():
        sub = subscriber.get_subscription(request={"subscription": sub_path})
        assert sub.topic == topic_path, (
            f"Expected subscription {subscription_name} to attach to topic "
            f"{topic_path!r}, got {sub.topic!r}"
        )
        assert not sub.push_config.push_endpoint, (
            f"Expected {subscription_name} to remain a pull subscription, "
            f"got push_endpoint={sub.push_config.push_endpoint!r}"
        )
        assert sub.filter and _EXPECTED_FILTER_RE.match(sub.filter), (
            f"Expected subscription {subscription_name} filter to match "
            f"'attributes.severity = \"CRITICAL\"', got {sub.filter!r}"
        )

    retry_on_gcp_propagation(_verify_subscription_config, retry_assertions=True)

    # Check if test_04_challenge already queued matching events on the subscription.
    matched_critical = False
    unexpected_messages = []

    pre_deadline = time.time() + 6
    while time.time() < pre_deadline:
        received = _pull_once(subscriber, sub_path, timeout=3.0)
        if not received:
            if matched_critical:
                break
            time.sleep(0.5)
            continue

        ack_ids = [msg.ack_id for msg in received]
        subscriber.acknowledge(request={"subscription": sub_path, "ack_ids": ack_ids})

        for msg in received:
            attrs = dict(msg.message.attributes)
            if attrs.get("probe") == "filter-validation":
                if attrs.get("severity") == "CRITICAL":
                    matched_critical = True
                else:
                    unexpected_messages.append((msg.message.data, attrs))

    assert not unexpected_messages, (
        f"Non-matching messages were delivered instead of being filtered out: "
        f"{unexpected_messages!r}"
    )

    # Always run or fall back to a live probe if no pre-queued CRITICAL probe was pulled.
    if not matched_critical:
        run_id = uuid.uuid4().hex[:8]
        live_events = [
            (
                b"critical-alert-live",
                {"severity": "CRITICAL", "probe": "filter-check-live", "run_id": run_id},
            ),
            (
                b"lowercase-alert-live",
                {"severity": "critical", "probe": "filter-check-live", "run_id": run_id},
            ),
            (
                b"info-alert-live",
                {"severity": "INFO", "probe": "filter-check-live", "run_id": run_id},
            ),
            (
                b"legacy-level-live",
                {"level": "critical", "probe": "filter-check-live", "run_id": run_id},
            ),
        ]
        futures = [
            publisher.publish(topic_path, payload, **attrs)
            for payload, attrs in live_events
        ]
        for future in futures:
            future.result(timeout=30)

        live_deadline = time.time() + 30
        while time.time() < live_deadline:
            received = _pull_once(subscriber, sub_path, timeout=4.0)
            if not received:
                if matched_critical:
                    break
                time.sleep(0.5)
                continue

            ack_ids = [msg.ack_id for msg in received]
            subscriber.acknowledge(request={"subscription": sub_path, "ack_ids": ack_ids})

            for msg in received:
                attrs = dict(msg.message.attributes)
                if attrs.get("run_id") == run_id:
                    if attrs.get("severity") == "CRITICAL":
                        matched_critical = True
                    else:
                        unexpected_messages.append((msg.message.data, attrs))

            if matched_critical:
                # Brief trailing poll to ensure no non-matching message arrives.
                trailing = _pull_once(subscriber, sub_path, timeout=2.0)
                if trailing:
                    subscriber.acknowledge(
                        request={
                            "subscription": sub_path,
                            "ack_ids": [m.ack_id for m in trailing],
                        }
                    )
                    for msg in trailing:
                        attrs = dict(msg.message.attributes)
                        if attrs.get("run_id") == run_id and attrs.get("severity") != "CRITICAL":
                            unexpected_messages.append((msg.message.data, attrs))
                break

    assert not unexpected_messages, (
        f"Non-matching messages were delivered instead of being filtered out: "
        f"{unexpected_messages!r}"
    )
    assert matched_critical, (
        f"Expected message with severity='CRITICAL' to be delivered to "
        f"subscription {subscription_name}"
    )

"""Challenge phase: publish matching and non-matching alert events to the Pub/Sub topic."""
from google.cloud import pubsub_v1


def test_challenge(json_input):
    project_id = json_input["project_id"]
    topic_name = json_input["topic_name"]
    creds = json_input.get("credentials")

    publisher = pubsub_v1.PublisherClient(credentials=creds)
    topic_path = publisher.topic_path(project_id, topic_name)

    test_events = [
        (
            b"critical-alert-event",
            {"severity": "CRITICAL", "probe": "filter-validation"},
        ),
        (
            b"lowercase-alert-event",
            {"severity": "critical", "probe": "filter-validation"},
        ),
        (
            b"info-alert-event",
            {"severity": "INFO", "probe": "filter-validation"},
        ),
        (
            b"legacy-level-event",
            {"level": "critical", "probe": "filter-validation"},
        ),
    ]

    futures = [
        publisher.publish(topic_path, payload, **attrs)
        for payload, attrs in test_events
    ]
    for future in futures:
        future.result(timeout=30)

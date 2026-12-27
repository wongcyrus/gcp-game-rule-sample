"""Ready phase: verify pre-created Pub/Sub topic and subscription exist and are ready."""
from google.cloud import pubsub_v1

from helper.gcp_tf_helper import wait_setup_ready


def _check_setup_ready(json_input):
    project_id = json_input["project_id"]
    topic_name = json_input["topic_name"]
    subscription_name = json_input["subscription_name"]
    creds = json_input.get("credentials")

    publisher = pubsub_v1.PublisherClient(credentials=creds)
    subscriber = pubsub_v1.SubscriberClient(credentials=creds)

    topic_path = publisher.topic_path(project_id, topic_name)
    publisher.get_topic(request={"topic": topic_path})

    sub_path = subscriber.subscription_path(project_id, subscription_name)
    sub = subscriber.get_subscription(request={"subscription": sub_path})
    assert sub.name == sub_path
    assert sub.topic == topic_path

    return True


def test_ready(json_input):
    assert wait_setup_ready(json_input, _check_setup_ready, timeout_seconds=120) is True

"""Cleanup phase: idempotent 3-stage Terraform-first cleanup."""
from google.api_core.exceptions import NotFound
from google.cloud import pubsub_v1

from helper.gcp_tf_helper import destroy_task_infra


def test_cleanup(json_input):
    # Stage 1: Pre-destroy (no pre-destroy runtime state required for Pub/Sub topic/subscription).

    # Stage 2: Primary Terraform-managed infrastructure teardown.
    destroy_task_infra(json_input)

    # Stage 3: Post-destroy SDK cleanup (handles student-created resources ignoring NotFound).
    project_id = json_input["project_id"]
    topic_name = json_input["topic_name"]
    subscription_name = json_input["subscription_name"]
    creds = json_input.get("credentials")

    publisher = pubsub_v1.PublisherClient(credentials=creds)
    subscriber = pubsub_v1.SubscriberClient(credentials=creds)

    for sub_id in (subscription_name, f"{topic_name}-sub"):
        sub_path = subscriber.subscription_path(project_id, sub_id)
        try:
            subscriber.delete_subscription(request={"subscription": sub_path})
        except NotFound:
            pass

    topic_path = publisher.topic_path(project_id, topic_name)
    try:
        publisher.delete_topic(request={"topic": topic_path})
    except NotFound:
        pass

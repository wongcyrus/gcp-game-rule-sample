"""Cleanup phase: idempotent 3-stage Terraform-first cleanup."""
from google.api_core.exceptions import NotFound
from google.cloud import pubsub_v1

from helper.gcp_tf_helper import destroy_task_infra


def test_cleanup(json_input):
    # Stage 1: Pre-destroy (no pre-destroy state clear required).

    # Stage 2: Primary Terraform-managed infrastructure teardown.
    destroy_task_infra(json_input)

    # Stage 3: Post-destroy SDK cleanup (idempotent fallback for unmanaged leftovers).
    project_id = json_input["project_id"]
    topic_name = json_input["topic_name"]
    subscription_name = json_input["subscription_name"]
    dlq_topic_name = json_input["dlq_topic_name"]
    dlq_subscription_name = json_input["dlq_subscription_name"]
    legacy_topic_name = json_input["legacy_topic_name"]
    creds = json_input.get("credentials")

    publisher = pubsub_v1.PublisherClient(credentials=creds)
    subscriber = pubsub_v1.SubscriberClient(credentials=creds)

    for s_name in (subscription_name, dlq_subscription_name):
        s_path = subscriber.subscription_path(project_id, s_name)
        try:
            subscriber.delete_subscription(request={"subscription": s_path})
        except NotFound:
            pass

    for t_name in (topic_name, dlq_topic_name, legacy_topic_name):
        t_path = publisher.topic_path(project_id, t_name)
        try:
            publisher.delete_topic(request={"topic": t_path})
        except NotFound:
            pass

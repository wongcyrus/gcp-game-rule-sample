"""Cleanup phase: idempotent 3-stage Terraform-first cleanup."""
from google.api_core.exceptions import NotFound
from google.cloud import pubsub_v1

from helper.gcp_tf_helper import destroy_task_infra


def test_cleanup(json_input):
    # Stage 1: Pre-destroy (no pre-destroy runtime state required for Pub/Sub schema/topic).

    # Stage 2: Primary Terraform-managed infrastructure teardown.
    destroy_task_infra(json_input)

    # Stage 3: Post-destroy SDK cleanup (handles student-created resources & default subscriptions).
    project_id = json_input["project_id"]
    schema_id = json_input["schema_id"]
    topic_name = json_input["topic_name"]
    creds = json_input.get("credentials")

    publisher = pubsub_v1.PublisherClient(credentials=creds)
    subscriber = pubsub_v1.SubscriberClient(credentials=creds)
    schema_client = pubsub_v1.SchemaServiceClient(credentials=creds)

    topic_path = publisher.topic_path(project_id, topic_name)
    schema_path = schema_client.schema_path(project_id, schema_id)

    try:
        for sub_name in publisher.list_topic_subscriptions(request={"topic": topic_path}):
            try:
                subscriber.delete_subscription(request={"subscription": sub_name})
            except NotFound:
                pass
    except NotFound:
        pass

    try:
        publisher.delete_topic(request={"topic": topic_path})
    except NotFound:
        pass

    try:
        schema_client.delete_schema(request={"name": schema_path})
    except NotFound:
        pass

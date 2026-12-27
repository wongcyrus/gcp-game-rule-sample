"""Cleanup phase: idempotent 3-stage Terraform-first cleanup."""
from google.api_core.exceptions import NotFound
from google.cloud import pubsub_v1, secretmanager

from helper.gcp_tf_helper import destroy_task_infra


def test_cleanup(json_input):
    project_id = json_input["project_id"]
    secret_id = json_input["secret_id"]
    topic_name = json_input["topic_name"]
    creds = json_input.get("credentials")

    # Stage 1: Pre-destroy — no runtime executions or blocking children to clear.

    # Stage 2: Primary Terraform-managed infrastructure teardown.
    destroy_task_infra(json_input)

    # Stage 3: Post-destroy SDK cleanup — idempotently remove any remaining resources.
    sm_client = secretmanager.SecretManagerServiceClient(credentials=creds)
    try:
        sm_client.delete_secret(
            request={"name": f"projects/{project_id}/secrets/{secret_id}"}
        )
    except NotFound:
        pass

    publisher = pubsub_v1.PublisherClient(credentials=creds)
    try:
        publisher.delete_topic(
            request={"topic": publisher.topic_path(project_id, topic_name)}
        )
    except NotFound:
        pass

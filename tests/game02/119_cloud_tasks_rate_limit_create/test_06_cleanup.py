"""Cleanup phase: idempotent 3-stage Terraform-first cleanup."""
from google.api_core.exceptions import NotFound
from google.cloud import tasks_v2

from helper.gcp_tf_helper import destroy_task_infra


def test_cleanup(json_input):
    # Stage 1: Pre-destroy (no pre-destroy runtime state required; deleting queue removes tasks).

    # Stage 2: Primary Terraform-managed infrastructure teardown.
    destroy_task_infra(json_input)

    # Stage 3: Post-destroy SDK cleanup (handles student-created queues in create tasks).
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    queue_name = json_input["queue_name"]
    creds = json_input.get("credentials")

    client = tasks_v2.CloudTasksClient(credentials=creds)
    queue_path = client.queue_path(project_id, gcp_region, queue_name)

    try:
        client.delete_queue(request={"name": queue_path})
    except NotFound:
        pass

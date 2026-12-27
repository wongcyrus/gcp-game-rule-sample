"""Cleanup phase: idempotent 3-stage Terraform-first cleanup."""
from google.api_core.exceptions import NotFound
from google.cloud import run_v2
from google.cloud import tasks_v2

from helper.gcp_tf_helper import destroy_task_infra


def test_cleanup(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    queue_name = json_input["queue_name"]
    service_name = json_input["service_name"]
    creds = json_input.get("credentials")

    tasks_client = tasks_v2.CloudTasksClient(credentials=creds)
    queue_path = tasks_client.queue_path(project_id, gcp_region, queue_name)

    # Stage 1: Pre-destroy (purge any pending or retrying tasks from the queue).
    try:
        tasks_client.purge_queue(request={"name": queue_path})
    except NotFound:
        pass

    # Stage 2: Primary Terraform-managed infrastructure teardown.
    destroy_task_infra(json_input)

    # Stage 3: Post-destroy SDK cleanup (idempotent fallback ignoring NotFound).
    try:
        tasks_client.delete_queue(request={"name": queue_path})
    except NotFound:
        pass

    run_client = run_v2.ServicesClient(credentials=creds)
    service_path = run_client.service_path(project_id, gcp_region, service_name)
    try:
        operation = run_client.delete_service(request={"name": service_path})
        operation.result(timeout=120)
    except NotFound:
        pass

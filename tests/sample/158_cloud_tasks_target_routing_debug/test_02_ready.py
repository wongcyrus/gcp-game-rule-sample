"""Ready phase: wait for Cloud Run service and Cloud Tasks queue to become ready."""
from google.api_core.exceptions import FailedPrecondition
from google.cloud import run_v2
from google.cloud import tasks_v2

from helper.gcp_tf_helper import wait_setup_ready


def _check_setup_ready(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    service_name = json_input["service_name"]
    queue_name = json_input["queue_name"]
    creds = json_input.get("credentials")

    run_client = run_v2.ServicesClient(credentials=creds)
    service_path = run_client.service_path(project_id, gcp_region, service_name)
    service = run_client.get_service(request={"name": service_path})
    if (
        not service.uri
        or service.reconciling
        or service.terminal_condition.state != run_v2.Condition.State.CONDITION_SUCCEEDED
    ):
        raise FailedPrecondition(f"Cloud Run service {service_name} is not ready yet")

    tasks_client = tasks_v2.CloudTasksClient(credentials=creds)
    queue_path = tasks_client.queue_path(project_id, gcp_region, queue_name)
    queue = tasks_client.get_queue(request={"name": queue_path})
    if queue.state not in (
        tasks_v2.Queue.State.PAUSED,
        tasks_v2.Queue.State.RUNNING,
    ):
        raise FailedPrecondition(
            f"Cloud Tasks queue {queue_name} is not provisioned yet (state={queue.state})"
        )

    return True


def test_ready(json_input):
    assert wait_setup_ready(json_input, check_fn=_check_setup_ready) is True

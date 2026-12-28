"""Ready phase: verify pre-created bucket, Cloud Run service, and Eventarc trigger are ready."""
from google.cloud import eventarc_v1, run_v2, storage

from helper.gcp_tf_helper import wait_setup_ready


def _check_setup_ready(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    trigger_name = json_input["trigger_name"]
    service_name = json_input["service_name"]
    bucket_name = json_input["bucket_name"]
    creds = json_input.get("credentials")

    storage_client = storage.Client(project=project_id, credentials=creds)
    storage_client.get_bucket(bucket_name)

    run_client = run_v2.ServicesClient(credentials=creds)
    service_path = run_client.service_path(project_id, gcp_region, service_name)
    service = run_client.get_service(request={"name": service_path})
    assert (
        service.terminal_condition.state == run_v2.Condition.State.CONDITION_SUCCEEDED
    ), (
        f"Expected initial Cloud Run service {service_name} to be ready, "
        f"got state={service.terminal_condition.state}"
    )

    eventarc_client = eventarc_v1.EventarcClient(credentials=creds)
    trigger_path = eventarc_client.trigger_path(project_id, gcp_region, trigger_name)
    trigger = eventarc_client.get_trigger(request={"name": trigger_path})
    assert trigger.name, f"Expected initial Eventarc trigger {trigger_name} to exist"
    return True


def test_ready(json_input):
    assert wait_setup_ready(json_input, _check_setup_ready, timeout_seconds=120) is True

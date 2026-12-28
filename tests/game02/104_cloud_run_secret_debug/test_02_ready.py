"""Ready phase: verify pre-created Cloud Run service and Secret Manager secret are ready."""
from google.cloud import run_v2, secretmanager_v1

from helper.gcp_tf_helper import wait_setup_ready


def _check_setup_ready(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    service_name = json_input["service_name"]
    secret_id = json_input["secret_id"]
    creds = json_input.get("credentials")

    secret_client = secretmanager_v1.SecretManagerServiceClient(credentials=creds)
    secret_path = secret_client.secret_path(project_id, secret_id)
    secret_client.get_secret(request={"name": secret_path})
    version = secret_client.access_secret_version(
        request={"name": f"{secret_path}/versions/latest"}
    )
    assert version.payload.data, f"Expected secret {secret_id} latest version to have payload"

    run_client = run_v2.ServicesClient(credentials=creds)
    service_path = run_client.service_path(project_id, gcp_region, service_name)
    service = run_client.get_service(request={"name": service_path})
    assert (
        service.terminal_condition.state == run_v2.Condition.State.CONDITION_SUCCEEDED
    ), (
        f"Expected initial Cloud Run service {service_name} to be ready, "
        f"got state={service.terminal_condition.state}"
    )
    return True


def test_ready(json_input):
    assert wait_setup_ready(json_input, _check_setup_ready, timeout_seconds=120) is True

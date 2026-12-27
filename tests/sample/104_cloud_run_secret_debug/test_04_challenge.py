"""Challenge phase: verify live Cloud Run revision readiness and Secret Manager version access."""
from google.cloud import run_v2, secretmanager_v1

from helper.gcp_tf_helper import retry_on_gcp_propagation


def test_challenge(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    service_name = json_input["service_name"]
    secret_id = json_input["secret_id"]
    creds = json_input.get("credentials")

    run_client = run_v2.ServicesClient(credentials=creds)
    secret_client = secretmanager_v1.SecretManagerServiceClient(credentials=creds)

    service_path = run_client.service_path(project_id, gcp_region, service_name)
    secret_path = secret_client.secret_path(project_id, secret_id)

    def _verify_live_runtime():
        secret_version = secret_client.access_secret_version(
            request={"name": f"{secret_path}/versions/latest"}
        )
        assert secret_version.payload.data, (
            f"Expected non-empty payload for secret {secret_id} latest version"
        )

        service = run_client.get_service(request={"name": service_path})
        assert (
            service.terminal_condition.state
            == run_v2.Condition.State.CONDITION_SUCCEEDED
        ), (
            f"Expected Cloud Run service {service_name} to be ready, "
            f"got state={service.terminal_condition.state} "
            f"message={service.terminal_condition.message!r}"
        )
        assert service.latest_ready_revision, (
            f"Expected Cloud Run service {service_name} to expose latest_ready_revision"
        )

    retry_on_gcp_propagation(_verify_live_runtime, retry_assertions=True)

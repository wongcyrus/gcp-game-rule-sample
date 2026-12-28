"""Ready phase: verify Compute Engine API is enabled and ready for VPC creation."""
from google.cloud import compute_v1

from helper.gcp_tf_helper import retry_on_gcp_propagation, wait_setup_ready


def test_ready(json_input):
    assert wait_setup_ready(json_input) is True

    project_id = json_input["project_id"]
    creds = json_input.get("credentials")
    networks_client = compute_v1.NetworksClient(credentials=creds)

    def _api_ready():
        list(networks_client.list(project=project_id))

    retry_on_gcp_propagation(_api_ready, retry_assertions=True)

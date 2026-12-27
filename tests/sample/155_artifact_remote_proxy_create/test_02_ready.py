"""Ready phase: verify Artifact Registry API is enabled and reachable."""
from google.cloud import artifactregistry_v1

from helper.gcp_tf_helper import wait_setup_ready


def _check_setup_ready(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    creds = json_input.get("credentials")

    client = artifactregistry_v1.ArtifactRegistryClient(credentials=creds)
    parent = f"projects/{project_id}/locations/{gcp_region}"
    pager = client.list_repositories(parent=parent)
    next(iter(pager.pages), None)
    return True


def test_ready(json_input):
    assert wait_setup_ready(json_input, _check_setup_ready, timeout_seconds=120) is True

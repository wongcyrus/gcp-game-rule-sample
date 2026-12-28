"""Ready phase: verify pre-created Artifact Registry repository and initial cleanup policy."""
from google.cloud import artifactregistry_v1

from helper.gcp_tf_helper import wait_setup_ready


def _check_setup_ready(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    repository_id = json_input["repository_id"]
    creds = json_input.get("credentials")

    client = artifactregistry_v1.ArtifactRegistryClient(credentials=creds)
    repo_name = (
        f"projects/{project_id}/locations/{gcp_region}/repositories/{repository_id}"
    )
    repo = client.get_repository(name=repo_name)

    repo_format = getattr(repo, "format_", getattr(repo, "format", None))
    assert repo_format == artifactregistry_v1.Repository.Format.DOCKER, (
        f"Expected initial repository {repository_id} to be DOCKER format, got {repo_format!r}"
    )
    assert len(repo.cleanup_policies) >= 1, (
        f"Expected initial repository {repository_id} to have its pre-configured cleanup policy"
    )
    return True


def test_ready(json_input):
    assert wait_setup_ready(json_input, _check_setup_ready, timeout_seconds=120) is True

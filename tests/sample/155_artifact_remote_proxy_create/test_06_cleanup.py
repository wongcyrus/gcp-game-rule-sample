"""Cleanup phase: idempotent 3-stage Terraform-first cleanup."""
from google.api_core.exceptions import NotFound
from google.cloud import artifactregistry_v1

from helper.gcp_tf_helper import destroy_task_infra


def test_cleanup(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    repository_id = json_input["repository_id"]
    creds = json_input.get("credentials")

    client = artifactregistry_v1.ArtifactRegistryClient(credentials=creds)
    repo_name = (
        f"projects/{project_id}/locations/{gcp_region}/repositories/{repository_id}"
    )

    # Stage 1: Pre-destroy — Artifact Registry repository deletion removes any cached
    # manifests and layers automatically, so no separate pre-destroy clearing is required.

    # Stage 2: Primary Terraform-managed infrastructure teardown.
    destroy_task_infra(json_input)

    # Stage 3: Post-destroy SDK cleanup — idempotently delete student-created or
    # leftover repository resources ignoring NotFound.
    try:
        operation = client.delete_repository(name=repo_name)
        operation.result(timeout=180)
    except NotFound:
        pass

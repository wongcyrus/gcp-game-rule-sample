"""Cleanup phase: idempotent 3-stage Terraform-first cleanup."""
from google.api_core.exceptions import NotFound
from google.cloud import secretmanager

from helper.gcp_tf_helper import destroy_task_infra


def test_cleanup(json_input):
    # Stage 1: Pre-destroy (no pre-destroy runtime state required for Secret Manager secret).

    # Stage 2: Primary Terraform-managed infrastructure teardown.
    destroy_task_infra(json_input)

    # Stage 3: Post-destroy SDK cleanup (handles student-created resources ignoring NotFound).
    project_id = json_input["project_id"]
    secret_id = json_input["secret_id"]
    creds = json_input.get("credentials")

    client = secretmanager.SecretManagerServiceClient(credentials=creds)
    secret_path = client.secret_path(project_id, secret_id)
    try:
        client.delete_secret(request={"name": secret_path})
    except NotFound:
        pass

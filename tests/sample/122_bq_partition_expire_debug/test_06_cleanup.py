"""Cleanup phase: idempotent 3-stage Terraform-first cleanup."""
from google.api_core.exceptions import NotFound
from google.cloud import bigquery

from helper.gcp_tf_helper import destroy_task_infra


def test_cleanup(json_input):
    # Stage 1: Pre-destroy (dataset has delete_contents_on_destroy = true).

    # Stage 2: Primary Terraform-managed infrastructure teardown.
    destroy_task_infra(json_input)

    # Stage 3: Post-destroy SDK cleanup (handles any unmanaged leftovers idempotently).
    project_id = json_input["project_id"]
    dataset_id = json_input["dataset_id"]
    creds = json_input.get("credentials")

    client = bigquery.Client(project=project_id, credentials=creds)
    dataset_ref = bigquery.DatasetReference(project_id, dataset_id)
    try:
        client.delete_dataset(dataset_ref, delete_contents=True, not_found_ok=True)
    except NotFound:
        pass

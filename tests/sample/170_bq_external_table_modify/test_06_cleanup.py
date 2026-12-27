"""Cleanup phase: idempotent 3-stage Terraform-first cleanup."""
from google.api_core.exceptions import NotFound
from google.cloud import bigquery, storage

from helper.gcp_tf_helper import destroy_task_infra


def test_cleanup(json_input):
    # Stage 1: Pre-destroy (dataset has delete_contents_on_destroy = true,
    # bucket has force_destroy = true).

    # Stage 2: Primary Terraform-managed infrastructure teardown.
    destroy_task_infra(json_input)

    # Stage 3: Post-destroy SDK cleanup (handles any unmanaged or recreated leftovers idempotently).
    project_id = json_input["project_id"]
    dataset_id = json_input["dataset_id"]
    bucket_name = json_input["bucket_name"]
    creds = json_input.get("credentials")

    bq_client = bigquery.Client(project=project_id, credentials=creds)
    dataset_ref = bigquery.DatasetReference(project_id, dataset_id)
    try:
        bq_client.delete_dataset(dataset_ref, delete_contents=True, not_found_ok=True)
    except NotFound:
        pass

    storage_client = storage.Client(project=project_id, credentials=creds)
    try:
        bucket = storage_client.bucket(bucket_name)
        bucket.delete(force=True)
    except NotFound:
        pass

"""Cleanup phase: idempotent 3-stage Terraform-first cleanup."""
from google.api_core.exceptions import NotFound
from google.cloud import storage

from helper.gcp_tf_helper import destroy_task_infra


def _empty_bucket_idempotent(client: storage.Client, bucket_name: str) -> None:
    try:
        bucket = client.get_bucket(bucket_name)
        blobs = list(client.list_blobs(bucket_name, versions=True))
        for blob in blobs:
            try:
                bucket.delete_blob(blob.name, generation=blob.generation)
            except NotFound:
                pass
    except NotFound:
        pass


def test_cleanup(json_input):
    project_id = json_input["project_id"]
    bucket_name = json_input["bucket_name"]
    creds = json_input.get("credentials")
    client = storage.Client(project=project_id, credentials=creds)

    # Stage 1: Pre-destroy — clear any objects/versions so bucket deletion cannot block.
    _empty_bucket_idempotent(client, bucket_name)

    # Stage 2: Primary Terraform-managed infrastructure teardown.
    destroy_task_infra(json_input)

    # Stage 3: Post-destroy SDK cleanup — idempotently remove any remaining bucket.
    _empty_bucket_idempotent(client, bucket_name)
    try:
        client.get_bucket(bucket_name).delete(force=True)
    except NotFound:
        pass

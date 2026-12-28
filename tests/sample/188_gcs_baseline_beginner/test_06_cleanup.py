"""Cleanup phase: idempotent 3-stage Terraform-first cleanup."""
from google.api_core.exceptions import NotFound
from google.cloud import storage

from helper.gcp_tf_helper import destroy_task_infra


def test_cleanup(json_input):
    # Stage 1: Pre-destroy (no pre-destroy runtime state required for an empty bucket).

    # Stage 2: Primary Terraform-managed infrastructure teardown.
    destroy_task_infra(json_input)

    # Stage 3: Post-destroy SDK cleanup (handles student-created buckets ignoring NotFound).
    project_id = json_input["project_id"]
    bucket_name = json_input["bucket_name"]
    creds = json_input.get("credentials")

    client = storage.Client(project=project_id, credentials=creds)

    try:
        bucket = client.get_bucket(bucket_name)
    except NotFound:
        return

    try:
        blobs = list(client.list_blobs(bucket_name, versions=True))
        if blobs:
            bucket.delete_blobs(blobs)
    except NotFound:
        return

    try:
        bucket.delete(force=True)
    except NotFound:
        pass

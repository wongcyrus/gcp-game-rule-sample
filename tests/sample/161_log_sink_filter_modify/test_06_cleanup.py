"""Cleanup phase: idempotent 3-stage Terraform-first cleanup."""
from google.api_core.exceptions import NotFound
from google.cloud import storage
from google.cloud.logging_v2.services.config_service_v2 import ConfigServiceV2Client

from helper.gcp_tf_helper import destroy_task_infra


def test_cleanup(json_input):
    # Stage 1: Pre-destroy (no running executions to cancel; GCS bucket uses force_destroy = true).

    # Stage 2: Primary Terraform-managed infrastructure teardown.
    destroy_task_infra(json_input)

    # Stage 3: Post-destroy SDK cleanup (idempotent fallback if student recreated resources).
    project_id = json_input["project_id"]
    bucket_name = json_input["bucket_name"]
    sink_name = json_input["sink_name"]
    creds = json_input.get("credentials")

    logging_client = ConfigServiceV2Client(credentials=creds)
    sink_path = f"projects/{project_id}/sinks/{sink_name}"
    try:
        logging_client.delete_sink(request={"sink_name": sink_path})
    except NotFound:
        pass

    storage_client = storage.Client(project=project_id, credentials=creds)
    try:
        bucket = storage_client.get_bucket(bucket_name)
        for blob in storage_client.list_blobs(bucket):
            try:
                blob.delete()
            except NotFound:
                pass
        bucket.delete(force=True)
    except NotFound:
        pass

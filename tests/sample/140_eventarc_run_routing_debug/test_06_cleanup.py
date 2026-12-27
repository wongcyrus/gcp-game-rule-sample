"""Cleanup phase: idempotent 3-stage Terraform-first cleanup."""
from google.api_core.exceptions import NotFound
from google.auth.transport.requests import AuthorizedSession
from google.cloud import eventarc_v1, run_v2, storage

from helper.gcp_tf_helper import destroy_task_infra


def test_cleanup(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    trigger_name = json_input["trigger_name"]
    service_name = json_input["service_name"]
    bucket_name = json_input["bucket_name"]
    service_account_id = json_input["service_account_id"]
    creds = json_input.get("credentials")

    # Stage 1: Pre-destroy non-Terraform object state in the source bucket.
    storage_client = storage.Client(project=project_id, credentials=creds)
    try:
        bucket = storage_client.get_bucket(bucket_name)
        blobs = list(bucket.list_blobs())
        if blobs:
            bucket.delete_blobs(blobs)
    except NotFound:
        pass

    # Stage 2: Primary Terraform-managed infrastructure teardown.
    destroy_task_infra(json_input)

    # Stage 3: Post-destroy SDK cleanup (handles any unmanaged leftovers idempotently).
    eventarc_client = eventarc_v1.EventarcClient(credentials=creds)
    trigger_path = eventarc_client.trigger_path(project_id, gcp_region, trigger_name)
    try:
        operation = eventarc_client.delete_trigger(request={"name": trigger_path})
        operation.result(timeout=120)
    except NotFound:
        pass

    run_client = run_v2.ServicesClient(credentials=creds)
    service_path = run_client.service_path(project_id, gcp_region, service_name)
    try:
        operation = run_client.delete_service(request={"name": service_path})
        operation.result(timeout=120)
    except NotFound:
        pass

    try:
        bucket = storage_client.get_bucket(bucket_name)
        bucket.delete(force=True)
    except NotFound:
        pass

    sa_email = f"{service_account_id}@{project_id}.iam.gserviceaccount.com"
    if creds is not None:
        session = AuthorizedSession(creds)
        resp = session.delete(
            f"https://iam.googleapis.com/v1/projects/{project_id}/serviceAccounts/{sa_email}",
            timeout=30,
        )
        if resp.status_code not in (200, 204, 404):
            resp.raise_for_status()

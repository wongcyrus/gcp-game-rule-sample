"""Cleanup phase: idempotent 3-stage Terraform-first cleanup."""
from google.api_core.exceptions import NotFound
from google.auth.transport.requests import AuthorizedSession
from google.cloud import run_v2, secretmanager_v1

from helper.gcp_tf_helper import destroy_task_infra


def test_cleanup(json_input):
    # Stage 1: Pre-destroy (no pre-destroy runtime state required).

    # Stage 2: Primary Terraform-managed infrastructure teardown.
    destroy_task_infra(json_input)

    # Stage 3: Post-destroy SDK cleanup (handles any unmanaged leftovers idempotently).
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    service_name = json_input["service_name"]
    secret_id = json_input["secret_id"]
    service_account_id = json_input["service_account_id"]
    creds = json_input.get("credentials")

    run_client = run_v2.ServicesClient(credentials=creds)
    secret_client = secretmanager_v1.SecretManagerServiceClient(credentials=creds)

    service_path = run_client.service_path(project_id, gcp_region, service_name)
    try:
        operation = run_client.delete_service(request={"name": service_path})
        operation.result(timeout=120)
    except NotFound:
        pass

    secret_path = secret_client.secret_path(project_id, secret_id)
    try:
        secret_client.delete_secret(request={"name": secret_path})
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

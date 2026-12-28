"""Cleanup phase: idempotent 3-stage Terraform-first cleanup."""
from google.api_core.exceptions import NotFound
from google.cloud import firestore_admin_v1

from helper.gcp_tf_helper import destroy_task_infra


def test_cleanup(json_input):
    project_id = json_input["project_id"]
    database_id = json_input["database_id"]
    creds = json_input.get("credentials")

    client = firestore_admin_v1.FirestoreAdminClient(credentials=creds)
    db_name = client.database_path(project_id, database_id)

    # Stage 1: Pre-destroy — Firestore database uses deletion_policy = "DELETE",
    # so no manual document pre-purge is required before Terraform destroy.

    # Stage 2: Primary Terraform-managed infrastructure teardown.
    destroy_task_infra(json_input)

    # Stage 3: Post-destroy SDK cleanup — idempotently delete the named database
    # (which also removes any remaining TTL policies/collections) if still present.
    try:
        operation = client.delete_database(name=db_name)
        operation.result(timeout=120)
    except NotFound:
        pass

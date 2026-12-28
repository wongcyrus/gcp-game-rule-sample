"""Cleanup phase: idempotent 3-stage Terraform-first cleanup."""
from google.api_core.exceptions import NotFound
from google.cloud import bigquery

from helper.gcp_tf_helper import destroy_task_infra


def test_cleanup(json_input):
    # Stage 1: Pre-destroy (both BigQuery datasets set delete_contents_on_destroy = true).

    # Stage 2: Primary Terraform-managed infrastructure teardown.
    destroy_task_infra(json_input)

    # Stage 3: Post-destroy SDK cleanup (handles any unmanaged leftovers idempotently).
    project_id = json_input["project_id"]
    source_dataset_id = json_input["source_dataset_id"]
    reporting_dataset_id = json_input["reporting_dataset_id"]
    viewer_sa_id = json_input["viewer_sa_id"]
    creds = json_input.get("credentials")

    bq_client = bigquery.Client(project=project_id, credentials=creds)
    for dataset_id in (reporting_dataset_id, source_dataset_id):
        dataset_ref = bigquery.DatasetReference(project_id, dataset_id)
        try:
            bq_client.delete_dataset(dataset_ref, delete_contents=True, not_found_ok=True)
        except NotFound:
            pass

    try:
        from google.cloud import iam_admin_v1

        iam_client = iam_admin_v1.IAMClient(credentials=creds)
        sa_name = (
            f"projects/{project_id}/serviceAccounts/"
            f"{viewer_sa_id}@{project_id}.iam.gserviceaccount.com"
        )
        iam_client.delete_service_account(name=sa_name)
    except (ImportError, NotFound):
        pass

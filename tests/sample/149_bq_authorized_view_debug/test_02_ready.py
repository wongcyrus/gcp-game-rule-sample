"""Ready phase: verify pre-created BigQuery datasets, table, un-authorized view, and IAM."""
from google.cloud import bigquery

from helper.gcp_tf_helper import wait_setup_ready


def _check_setup_ready(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    source_dataset_id = json_input["source_dataset_id"]
    source_table_id = json_input["source_table_id"]
    reporting_dataset_id = json_input["reporting_dataset_id"]
    reporting_view_id = json_input["reporting_view_id"]
    viewer_sa_id = json_input["viewer_sa_id"]
    creds = json_input.get("credentials")

    client = bigquery.Client(project=project_id, credentials=creds)

    source_dataset = client.get_dataset(f"{project_id}.{source_dataset_id}")
    assert source_dataset.location == gcp_region, (
        f"Expected source dataset {source_dataset_id!r} in {gcp_region!r}, "
        f"got {source_dataset.location!r}"
    )

    source_table = client.get_table(f"{project_id}.{source_dataset_id}.{source_table_id}")
    assert source_table.table_type == "TABLE", (
        f"Expected {source_table_id!r} to be TABLE, got {source_table.table_type!r}"
    )

    reporting_dataset = client.get_dataset(f"{project_id}.{reporting_dataset_id}")
    assert reporting_dataset.location == gcp_region, (
        f"Expected reporting dataset {reporting_dataset_id!r} in {gcp_region!r}, "
        f"got {reporting_dataset.location!r}"
    )

    reporting_view = client.get_table(
        f"{project_id}.{reporting_dataset_id}.{reporting_view_id}"
    )
    assert reporting_view.table_type == "VIEW", (
        f"Expected {reporting_view_id!r} to be VIEW, got {reporting_view.table_type!r}"
    )

    viewer_email = f"{viewer_sa_id}@{project_id}.iam.gserviceaccount.com"
    viewer_member = f"serviceAccount:{viewer_email}"
    has_reporting_acl = any(
        entry.entity_id in (viewer_email, viewer_member)
        and entry.role in ("READER", "roles/bigquery.dataViewer")
        for entry in reporting_dataset.access_entries
    )
    assert has_reporting_acl, (
        f"Expected {viewer_member!r} to have dataViewer access on {reporting_dataset_id!r}, "
        f"got access_entries={reporting_dataset.access_entries!r}"
    )

    has_authorized_view = any(
        entry.entity_type == "view"
        and isinstance(entry.entity_id, dict)
        and entry.entity_id.get("projectId") == project_id
        and entry.entity_id.get("datasetId") == reporting_dataset_id
        and entry.entity_id.get("tableId") == reporting_view_id
        for entry in source_dataset.access_entries
    )
    assert not has_authorized_view, (
        f"Expected initial setup source dataset {source_dataset_id!r} NOT to authorize "
        f"view {reporting_view_id!r} yet"
    )
    return True


def test_ready(json_input):
    assert wait_setup_ready(json_input, _check_setup_ready, timeout_seconds=120) is True

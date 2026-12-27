"""Check phase: verify authorized view registration, least-privilege IAM, and view query."""
from google.cloud import bigquery

from helper.gcp_tf_helper import retry_on_gcp_propagation


def test_check(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    source_dataset_id = json_input["source_dataset_id"]
    source_table_id = json_input["source_table_id"]
    reporting_dataset_id = json_input["reporting_dataset_id"]
    reporting_view_id = json_input["reporting_view_id"]
    viewer_sa_id = json_input["viewer_sa_id"]
    creds = json_input.get("credentials")

    client = bigquery.Client(project=project_id, credentials=creds)
    viewer_email = f"{viewer_sa_id}@{project_id}.iam.gserviceaccount.com"
    viewer_member = f"serviceAccount:{viewer_email}"

    def _verify_authorized_view_and_iam():
        source_dataset = client.get_dataset(f"{project_id}.{source_dataset_id}")
        assert source_dataset.location == gcp_region, (
            f"Expected source dataset {source_dataset_id!r} in {gcp_region!r}, "
            f"got {source_dataset.location!r}"
        )

        source_table = client.get_table(
            f"{project_id}.{source_dataset_id}.{source_table_id}"
        )
        assert source_table.table_type == "TABLE", (
            f"Expected {source_table_id!r} to remain a TABLE"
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
            f"Expected {reporting_view_id!r} to remain a VIEW, got {reporting_view.table_type!r}"
        )
        view_columns = {field.name for field in reporting_view.schema}
        assert "customer_email" not in view_columns, (
            f"Reporting view {reporting_view_id!r} must not expose 'customer_email'"
        )
        assert {"region", "order_count", "total_amount"}.issubset(view_columns), (
            f"Reporting view {reporting_view_id!r} missing expected columns, got {view_columns!r}"
        )

        has_authorized_view = any(
            entry.entity_type == "view"
            and isinstance(entry.entity_id, dict)
            and entry.entity_id.get("projectId") == project_id
            and entry.entity_id.get("datasetId") == reporting_dataset_id
            and entry.entity_id.get("tableId") == reporting_view_id
            for entry in source_dataset.access_entries
        )
        assert has_authorized_view, (
            f"Expected view {project_id}.{reporting_dataset_id}.{reporting_view_id} to be "
            f"listed in source dataset {source_dataset_id!r} authorized views"
        )

        has_source_acl = any(
            entry.entity_id in (viewer_email, viewer_member)
            for entry in source_dataset.access_entries
        )
        assert not has_source_acl, (
            f"Service account {viewer_email!r} must NOT have direct access on source dataset "
            f"{source_dataset_id!r}; use an authorized view instead"
        )

        has_reporting_acl = any(
            entry.entity_id in (viewer_email, viewer_member)
            and entry.role in ("READER", "roles/bigquery.dataViewer")
            for entry in reporting_dataset.access_entries
        )
        assert has_reporting_acl, (
            f"Expected {viewer_email!r} to retain BigQuery Data Viewer access on "
            f"reporting dataset {reporting_dataset_id!r}, "
            f"got access_entries={reporting_dataset.access_entries!r}"
        )

    retry_on_gcp_propagation(_verify_authorized_view_and_iam)

    def _verify_view_query_results():
        query_sql = (
            f"SELECT region, order_count, total_amount "
            f"FROM `{project_id}.{reporting_dataset_id}.{reporting_view_id}`"
        )
        job = client.query(query_sql, location=gcp_region)
        rows = {row["region"]: row for row in job.result(timeout=60)}
        assert "north-america" in rows and "europe" in rows, (
            f"Expected aggregated rows for 'north-america' and 'europe', got {list(rows.keys())!r}"
        )
        assert rows["north-america"]["order_count"] >= 2, (
            f"Expected >= 2 orders for 'north-america', got {rows['north-america']['order_count']}"
        )
        assert rows["north-america"]["total_amount"] >= 200.0, (
            f"Expected total_amount >= 200.0 for 'north-america', "
            f"got {rows['north-america']['total_amount']}"
        )
        assert rows["europe"]["order_count"] >= 1, (
            f"Expected >= 1 order for 'europe', got {rows['europe']['order_count']}"
        )
        assert rows["europe"]["total_amount"] >= 310.0, (
            f"Expected total_amount >= 310.0 for 'europe', got {rows['europe']['total_amount']}"
        )

    retry_on_gcp_propagation(_verify_view_query_results)

"""Check phase: verify BigQuery external table autodetect, skip_leading_rows=1, and query execution."""
from google.cloud import bigquery

from helper.gcp_tf_helper import retry_on_gcp_propagation


def test_check(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    bucket_name = json_input["bucket_name"]
    dataset_id = json_input["dataset_id"]
    table_id = json_input["table_id"]
    creds = json_input.get("credentials")

    client = bigquery.Client(project=project_id, credentials=creds)
    table_ref = f"{project_id}.{dataset_id}.{table_id}"
    expected_uri = f"gs://{bucket_name}/orders.csv"

    def _verify_external_table_config():
        dataset = client.get_dataset(f"{project_id}.{dataset_id}")
        assert dataset.location == gcp_region, (
            f"Expected dataset {dataset_id!r} in {gcp_region!r}, got {dataset.location!r}"
        )

        table = client.get_table(table_ref)
        assert table.table_type == "EXTERNAL", (
            f"Expected table {table_id!r} to remain an EXTERNAL table, got {table.table_type!r}"
        )

        ext = table.external_data_configuration
        assert ext is not None, (
            f"Expected external_data_configuration to be present on {table_id!r}"
        )
        assert ext.source_format == "CSV", (
            f"Expected source_format='CSV' on {table_id!r}, got {ext.source_format!r}"
        )
        assert expected_uri in (ext.source_uris or []), (
            f"Expected {expected_uri!r} in source_uris on {table_id!r}, got {ext.source_uris!r}"
        )
        assert ext.autodetect is True, (
            f"Expected autodetect=True on {table_id!r}, got {ext.autodetect!r}"
        )
        assert ext.csv_options is not None and ext.csv_options.skip_leading_rows == 1, (
            f"Expected csv_options.skip_leading_rows=1 on {table_id!r}, "
            f"got {ext.csv_options.skip_leading_rows if ext.csv_options else None!r}"
        )

        field_names = {field.name for field in (table.schema or [])}
        assert {"order_id", "customer_id", "amount", "order_date"}.issubset(field_names), (
            f"Expected schema fields order_id, customer_id, amount, order_date on {table_id!r}, "
            f"got {sorted(field_names)!r}"
        )

    retry_on_gcp_propagation(_verify_external_table_config)

    def _verify_external_query():
        query_sql = (
            f"SELECT order_id, customer_id, amount, order_date "
            f"FROM `{table_ref}` ORDER BY order_id"
        )
        job = client.query(query_sql, location=gcp_region)
        rows = list(job.result(timeout=60))
        assert len(rows) == 3, (
            f"Expected 3 data rows (header skipped) from `{table_ref}`, got {len(rows)}"
        )
        assert rows[0]["order_id"] == "ORD-1001", (
            f"Expected first order_id 'ORD-1001', got {rows[0]['order_id']!r}"
        )
        total_amount = round(sum(float(row["amount"]) for row in rows), 2)
        assert total_amount == 435.45, (
            f"Expected total order amount 435.45 from `{table_ref}`, got {total_amount}"
        )

    retry_on_gcp_propagation(_verify_external_query)

"""Check phase: verify BigQuery partition filter, 30-day expiration, and filterless queries."""
from google.cloud import bigquery

from helper.gcp_tf_helper import retry_on_gcp_propagation


def test_check(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    dataset_id = json_input["dataset_id"]
    table_id = json_input["table_id"]
    creds = json_input.get("credentials")

    client = bigquery.Client(project=project_id, credentials=creds)
    table_ref = f"{project_id}.{dataset_id}.{table_id}"

    def _verify_table_config():
        dataset = client.get_dataset(f"{project_id}.{dataset_id}")
        assert dataset.location == gcp_region, (
            f"Expected dataset {dataset_id!r} in {gcp_region!r}, got {dataset.location!r}"
        )

        table = client.get_table(table_ref)
        assert table.time_partitioning is not None, (
            f"Expected table {table_id!r} to remain time-partitioned"
        )
        assert table.time_partitioning.type_ == "DAY", (
            f"Expected DAY time partitioning, got {table.time_partitioning.type_!r}"
        )
        assert table.time_partitioning.field == "event_date", (
            f"Expected partition field 'event_date', got {table.time_partitioning.field!r}"
        )
        assert not table.require_partition_filter, (
            f"Expected require_partition_filter to be disabled (False) on {table_id!r}, "
            f"got {table.require_partition_filter!r}"
        )
        expiration_ms = table.time_partitioning.expiration_ms
        assert expiration_ms is not None and expiration_ms >= 2592000000, (
            f"Expected partition expiration_ms >= 2592000000 (30 days) on {table_id!r}, "
            f"got {expiration_ms!r}"
        )

    retry_on_gcp_propagation(_verify_table_config)

    def _verify_filterless_query():
        query_sql = f"SELECT COUNT(*) AS total_rows FROM `{table_ref}`"
        job = client.query(query_sql, location=gcp_region)
        rows = list(job.result(timeout=60))
        total_rows = rows[0]["total_rows"] if rows else 0
        assert total_rows >= 2, (
            f"Expected filterless query on `{table_ref}` to return at least 2 ingested rows, "
            f"got {total_rows}"
        )

    retry_on_gcp_propagation(_verify_filterless_query)

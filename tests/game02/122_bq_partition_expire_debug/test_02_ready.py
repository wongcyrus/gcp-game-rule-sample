"""Ready phase: verify pre-created BigQuery dataset and partitioned table are provisioned."""
from google.cloud import bigquery

from helper.gcp_tf_helper import wait_setup_ready


def _check_setup_ready(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    dataset_id = json_input["dataset_id"]
    table_id = json_input["table_id"]
    creds = json_input.get("credentials")

    client = bigquery.Client(project=project_id, credentials=creds)
    dataset = client.get_dataset(f"{project_id}.{dataset_id}")
    assert dataset.location == gcp_region, (
        f"Expected dataset {dataset_id!r} in {gcp_region!r}, got {dataset.location!r}"
    )

    table = client.get_table(f"{project_id}.{dataset_id}.{table_id}")
    assert table.time_partitioning is not None, (
        f"Expected table {table_id!r} to have time_partitioning configured"
    )
    assert table.time_partitioning.type_ == "DAY", (
        f"Expected DAY time partitioning, got {table.time_partitioning.type_!r}"
    )
    assert table.time_partitioning.field == "event_date", (
        f"Expected partition field 'event_date', got {table.time_partitioning.field!r}"
    )
    assert table.require_partition_filter is True, (
        f"Expected initial setup table {table_id!r} to have require_partition_filter=True"
    )
    assert table.time_partitioning.expiration_ms == 86400000, (
        f"Expected initial partition expiration_ms=86400000 (1 day), "
        f"got {table.time_partitioning.expiration_ms}"
    )
    return True


def test_ready(json_input):
    assert wait_setup_ready(json_input, _check_setup_ready, timeout_seconds=120) is True

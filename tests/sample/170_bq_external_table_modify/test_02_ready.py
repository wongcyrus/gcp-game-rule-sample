"""Ready phase: verify pre-created GCS CSV object and misconfigured BigQuery external table."""
from google.cloud import bigquery, storage

from helper.gcp_tf_helper import wait_setup_ready


def _check_setup_ready(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    bucket_name = json_input["bucket_name"]
    dataset_id = json_input["dataset_id"]
    table_id = json_input["table_id"]
    creds = json_input.get("credentials")

    storage_client = storage.Client(project=project_id, credentials=creds)
    bucket = storage_client.get_bucket(bucket_name)
    assert bucket.location.lower() == gcp_region.lower(), (
        f"Expected bucket {bucket_name!r} in {gcp_region!r}, got {bucket.location!r}"
    )
    blob = bucket.blob("orders.csv")
    assert blob.exists(storage_client), (
        f"Expected CSV object 'orders.csv' in bucket {bucket_name!r}"
    )

    bq_client = bigquery.Client(project=project_id, credentials=creds)
    dataset = bq_client.get_dataset(f"{project_id}.{dataset_id}")
    assert dataset.location == gcp_region, (
        f"Expected dataset {dataset_id!r} in {gcp_region!r}, got {dataset.location!r}"
    )

    table = bq_client.get_table(f"{project_id}.{dataset_id}.{table_id}")
    assert table.table_type == "EXTERNAL", (
        f"Expected table {table_id!r} to be EXTERNAL, got {table.table_type!r}"
    )
    ext = table.external_data_configuration
    assert ext is not None, (
        f"Expected external_data_configuration on {table_id!r}"
    )
    assert ext.source_format == "CSV", (
        f"Expected source_format='CSV', got {ext.source_format!r}"
    )
    expected_uri = f"gs://{bucket_name}/orders.csv"
    assert expected_uri in (ext.source_uris or []), (
        f"Expected {expected_uri!r} in source_uris, got {ext.source_uris!r}"
    )
    assert ext.autodetect is False, (
        f"Expected initial setup external table {table_id!r} to have autodetect=False"
    )
    skip_rows = ext.csv_options.skip_leading_rows if ext.csv_options else 0
    assert (skip_rows or 0) == 0, (
        f"Expected initial setup external table {table_id!r} to have skip_leading_rows=0, "
        f"got {skip_rows!r}"
    )
    return True


def test_ready(json_input):
    assert wait_setup_ready(json_input, _check_setup_ready, timeout_seconds=120) is True

"""Challenge phase: populate sample order rows in the source BigQuery table."""
from google.cloud import bigquery

from helper.gcp_tf_helper import retry_on_gcp_propagation


def test_challenge(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    source_dataset_id = json_input["source_dataset_id"]
    source_table_id = json_input["source_table_id"]
    creds = json_input.get("credentials")

    client = bigquery.Client(project=project_id, credentials=creds)
    full_table_id = f"`{project_id}.{source_dataset_id}.{source_table_id}`"

    def _seed_source_orders():
        count_job = client.query(
            f"SELECT COUNT(*) AS row_count FROM {full_table_id}",
            location=gcp_region,
        )
        rows = list(count_job.result(timeout=60))
        if rows and rows[0]["row_count"] > 0:
            return

        insert_sql = f"""
        INSERT INTO {full_table_id} (order_id, customer_email, region, amount)
        VALUES
          ('ord-1001', 'alice@example.com', 'north-america', 125.50),
          ('ord-1002', 'bob@example.com', 'north-america', 74.50),
          ('ord-1003', 'carol@example.com', 'europe', 310.00)
        """
        job = client.query(insert_sql, location=gcp_region)
        job.result(timeout=60)

    retry_on_gcp_propagation(_seed_source_orders)

"""Challenge phase: ingest sample partitioned event records into the BigQuery table."""
from google.cloud import bigquery

from helper.gcp_tf_helper import retry_on_gcp_propagation


def test_challenge(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    dataset_id = json_input["dataset_id"]
    table_id = json_input["table_id"]
    creds = json_input.get("credentials")

    client = bigquery.Client(project=project_id, credentials=creds)
    full_table_id = f"`{project_id}.{dataset_id}.{table_id}`"

    def _ingest_events():
        insert_sql = f"""
        INSERT INTO {full_table_id} (event_id, event_date, event_type, payload)
        VALUES
          ('evt-today-001', CURRENT_DATE(), 'checkout_completed', '{{"amount": 49.99}}'),
          ('evt-hist-002', DATE_SUB(CURRENT_DATE(), INTERVAL 5 DAY), 'session_started', '{{"source": "web"}}')
        """
        job = client.query(insert_sql, location=gcp_region)
        job.result(timeout=60)

    retry_on_gcp_propagation(_ingest_events)

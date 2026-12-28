"""Challenge phase: emit real application ERROR and INFO log entries to trigger metric evaluation."""
from google.cloud import logging as cloud_logging

from helper.gcp_tf_helper import retry_on_gcp_propagation


def test_challenge(json_input):
    project_id = json_input["project_id"]
    log_name = json_input["log_name"]
    creds = json_input.get("credentials")

    logging_client = cloud_logging.Client(project=project_id, credentials=creds)
    logger = logging_client.logger(log_name)

    def _emit_test_logs():
        logger.log_struct(
            {
                "service": "orders-api",
                "status": "ok",
                "message": "Health check completed",
            },
            severity="INFO",
        )
        logger.log_struct(
            {
                "service": "orders-api",
                "status": "error",
                "error_code": "DB_CONN_TIMEOUT",
                "message": "Failed to acquire database connection within timeout",
            },
            severity="ERROR",
        )
        logger.log_struct(
            {
                "service": "orders-api",
                "status": "error",
                "error_code": "UPSTREAM_503",
                "message": "Upstream payment gateway returned HTTP 503",
            },
            severity="ERROR",
        )

    retry_on_gcp_propagation(_emit_test_logs)

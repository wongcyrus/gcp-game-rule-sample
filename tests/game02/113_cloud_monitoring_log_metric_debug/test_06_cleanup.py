"""Cleanup phase: idempotent 3-stage Terraform-first cleanup."""
from google.api_core.exceptions import NotFound
from google.cloud import logging as cloud_logging
from google.cloud.logging_v2.services.metrics_service_v2 import MetricsServiceV2Client

from helper.gcp_tf_helper import destroy_task_infra


def test_cleanup(json_input):
    # Stage 1: Pre-destroy (no pre-destroy runtime state required).

    # Stage 2: Primary Terraform-managed infrastructure teardown.
    destroy_task_infra(json_input)

    # Stage 3: Post-destroy SDK cleanup (handles any unmanaged leftovers idempotently).
    project_id = json_input["project_id"]
    metric_name = json_input["metric_name"]
    log_name = json_input["log_name"]
    creds = json_input.get("credentials")

    metrics_client = MetricsServiceV2Client(credentials=creds)
    metric_resource_name = f"projects/{project_id}/metrics/{metric_name}"
    try:
        metrics_client.delete_log_metric(request={"metric_name": metric_resource_name})
    except NotFound:
        pass

    logging_client = cloud_logging.Client(project=project_id, credentials=creds)
    try:
        logging_client.logger(log_name).delete()
    except NotFound:
        pass

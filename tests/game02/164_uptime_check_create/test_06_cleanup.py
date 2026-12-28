"""Cleanup phase: idempotent 3-stage Terraform-first cleanup."""
from google.api_core.exceptions import NotFound
from google.cloud import monitoring_v3

from helper.gcp_tf_helper import destroy_task_infra


def test_cleanup(json_input):
    # Stage 1: Pre-destroy (no pre-destroy runtime state required).

    # Stage 2: Primary Terraform-managed infrastructure teardown.
    destroy_task_infra(json_input)

    # Stage 3: Post-destroy SDK cleanup — idempotently remove any remaining uptime check.
    project_id = json_input["project_id"]
    uptime_check_name = json_input["uptime_check_name"]
    creds = json_input.get("credentials")

    client = monitoring_v3.UptimeCheckServiceClient(credentials=creds)
    parent = f"projects/{project_id}"

    for cfg in client.list_uptime_check_configs(request={"parent": parent}):
        if cfg.display_name == uptime_check_name:
            try:
                client.delete_uptime_check_config(request={"name": cfg.name})
            except NotFound:
                pass

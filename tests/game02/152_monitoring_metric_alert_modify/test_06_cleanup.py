"""Cleanup phase: idempotent 3-stage Terraform-first cleanup."""
from google.api_core.exceptions import NotFound
from google.cloud import monitoring_v3

from helper.gcp_tf_helper import destroy_task_infra


def test_cleanup(json_input):
    # Stage 1: Pre-destroy (no pre-destroy runtime state required).

    # Stage 2: Primary Terraform-managed infrastructure teardown.
    destroy_task_infra(json_input)

    # Stage 3: Post-destroy SDK cleanup — idempotently remove any remaining alert policy.
    project_id = json_input["project_id"]
    policy_display_name = json_input["policy_display_name"]
    creds = json_input.get("credentials")

    client = monitoring_v3.AlertPolicyServiceClient(credentials=creds)
    project_name = f"projects/{project_id}"

    for policy in client.list_alert_policies(request={"name": project_name}):
        if policy.display_name == policy_display_name:
            try:
                client.delete_alert_policy(request={"name": policy.name})
            except NotFound:
                pass

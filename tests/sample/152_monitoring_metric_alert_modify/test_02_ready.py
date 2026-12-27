"""Ready phase: verify pre-created Cloud Monitoring alert policy is visible."""
from google.cloud import monitoring_v3

from helper.gcp_tf_helper import wait_setup_ready


def _check_setup_ready(json_input):
    project_id = json_input["project_id"]
    policy_display_name = json_input["policy_display_name"]
    creds = json_input.get("credentials")

    client = monitoring_v3.AlertPolicyServiceClient(credentials=creds)
    project_name = f"projects/{project_id}"

    policies = [
        p
        for p in client.list_alert_policies(request={"name": project_name})
        if p.display_name == policy_display_name
    ]
    assert len(policies) == 1, (
        f"Expected initial alert policy {policy_display_name!r} to exist, "
        f"found {len(policies)}"
    )
    policy = policies[0]
    assert policy.enabled is True, (
        f"Expected initial alert policy {policy_display_name!r} to be enabled"
    )
    assert len(policy.conditions) == 1, (
        f"Expected initial alert policy {policy_display_name!r} to have 1 condition, "
        f"found {len(policy.conditions)}"
    )
    return True


def test_ready(json_input):
    assert wait_setup_ready(json_input, _check_setup_ready, timeout_seconds=120) is True

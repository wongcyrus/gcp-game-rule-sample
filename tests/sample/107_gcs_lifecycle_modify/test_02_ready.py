"""Ready phase: verify pre-created Cloud Storage bucket and initial lifecycle state."""
from google.cloud import storage

from helper.gcp_tf_helper import wait_setup_ready


def _check_setup_ready(json_input):
    project_id = json_input["project_id"]
    bucket_name = json_input["bucket_name"]
    creds = json_input.get("credentials")

    client = storage.Client(project=project_id, credentials=creds)
    bucket = client.get_bucket(bucket_name)

    assert bucket.versioning_enabled is True, (
        f"Expected initial bucket {bucket_name} to have versioning enabled"
    )
    rules = list(bucket.lifecycle_rules)
    assert len(rules) >= 1, (
        f"Expected initial bucket {bucket_name} to have its pre-configured lifecycle rule"
    )
    return True


def test_ready(json_input):
    assert wait_setup_ready(json_input, _check_setup_ready, timeout_seconds=120) is True

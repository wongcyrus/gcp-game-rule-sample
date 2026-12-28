"""Setup phase: deploy initial misconfigured Cloud Monitoring alert policy."""
from helper.gcp_tf_helper import deploy_setup


def test_setup(json_input):
    deploy_setup(json_input)

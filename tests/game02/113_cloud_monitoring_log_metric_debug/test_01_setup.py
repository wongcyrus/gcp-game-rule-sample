"""Setup phase: deploy initial Cloud Logging log-based counter metric with broken severity filter."""
from helper.gcp_tf_helper import deploy_setup


def test_setup(json_input):
    deploy_setup(json_input)

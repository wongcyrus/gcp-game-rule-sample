"""Setup phase: deploy initial misconfigured Log Router sink and GCS bucket."""
from helper.gcp_tf_helper import deploy_setup


def test_setup(json_input):
    deploy_setup(json_input)

"""Setup phase: deploy initial Pub/Sub topic and misconfigured filtered pull subscription."""
from helper.gcp_tf_helper import deploy_setup


def test_setup(json_input):
    deploy_setup(json_input)

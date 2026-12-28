"""Setup phase: deploy initial Pub/Sub topics, DLQ subscription, and misconfigured subscription."""
from helper.gcp_tf_helper import deploy_setup


def test_setup(json_input):
    deploy_setup(json_input)

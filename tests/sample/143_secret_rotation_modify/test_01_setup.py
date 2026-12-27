"""Setup phase: deploy initial Secret Manager secret without rotation and Pub/Sub topic."""
from helper.gcp_tf_helper import deploy_setup


def test_setup(json_input):
    deploy_setup(json_input)

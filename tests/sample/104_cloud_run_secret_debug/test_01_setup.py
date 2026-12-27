"""Setup phase: deploy initial Cloud Run service, Secret Manager secret, and runtime SA."""
from helper.gcp_tf_helper import deploy_setup


def test_setup(json_input):
    deploy_setup(json_input)

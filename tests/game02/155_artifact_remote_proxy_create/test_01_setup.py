"""Setup phase: enable Artifact Registry API for the create task."""
from helper.gcp_tf_helper import deploy_setup


def test_setup(json_input):
    deploy_setup(json_input)

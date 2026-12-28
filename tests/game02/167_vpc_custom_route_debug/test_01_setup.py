"""Setup phase: enable Compute Engine API and deploy broken VPC route scenario."""
from helper.gcp_tf_helper import deploy_setup


def test_setup(json_input):
    deploy_setup(json_input)

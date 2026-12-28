"""Setup phase: deploy broken Cloud Tasks queue and private Cloud Run target via setup.tf."""
from helper.gcp_tf_helper import deploy_setup


def test_setup(json_input):
    deploy_setup(json_input)

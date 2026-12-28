"""Setup phase: deploy initial Cloud Storage bucket with incomplete lifecycle configuration."""
from helper.gcp_tf_helper import deploy_setup


def test_setup(json_input):
    deploy_setup(json_input)

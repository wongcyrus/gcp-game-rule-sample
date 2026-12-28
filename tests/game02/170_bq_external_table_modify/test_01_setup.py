"""Setup phase: deploy initial Cloud Storage CSV and misconfigured BigQuery external table."""
from helper.gcp_tf_helper import deploy_setup


def test_setup(json_input):
    deploy_setup(json_input)

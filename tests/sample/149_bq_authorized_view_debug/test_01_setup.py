"""Setup phase: deploy initial BigQuery datasets, source table, view, and viewer SA."""
from helper.gcp_tf_helper import deploy_setup


def test_setup(json_input):
    deploy_setup(json_input)

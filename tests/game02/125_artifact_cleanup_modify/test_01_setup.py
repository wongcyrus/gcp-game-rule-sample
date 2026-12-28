"""Setup phase: deploy initial Artifact Registry repository with aggressive cleanup policy."""
from helper.gcp_tf_helper import deploy_setup


def test_setup(json_input):
    deploy_setup(json_input)

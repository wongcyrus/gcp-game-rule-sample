"""Setup phase: deploy initial Firestore Native database with misconfigured TTL policy."""
from helper.gcp_tf_helper import deploy_setup


def test_setup(json_input):
    deploy_setup(json_input)

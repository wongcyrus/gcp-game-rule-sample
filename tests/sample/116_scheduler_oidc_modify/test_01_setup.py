"""Setup phase: deploy initial Cloud Run target, invoker SA, and misconfigured Cloud Scheduler job."""
from helper.gcp_tf_helper import deploy_setup


def test_setup(json_input):
    deploy_setup(json_input)

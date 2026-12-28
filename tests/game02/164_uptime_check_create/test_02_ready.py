"""Ready phase: verify setup environment is ready."""
from helper.gcp_tf_helper import wait_setup_ready


def test_ready(json_input):
    assert wait_setup_ready(json_input) is True

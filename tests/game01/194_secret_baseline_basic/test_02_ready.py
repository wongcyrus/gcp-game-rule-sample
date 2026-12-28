"""Ready phase: wait for setup readiness."""
from helper.gcp_tf_helper import wait_setup_ready


def test_ready(json_input):
    assert wait_setup_ready(json_input) is True

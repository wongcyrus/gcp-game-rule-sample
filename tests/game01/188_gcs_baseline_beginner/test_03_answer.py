"""Answer phase: deploy reference answer.tf (or wrong_answer.tf via env)."""
from helper.gcp_tf_helper import deploy_answer


def test_answer(json_input):
    deploy_answer(json_input)

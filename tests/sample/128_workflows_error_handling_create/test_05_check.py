"""Check phase: verify Cloud Workflow existence, try/retry/except source, and live HTTP executions."""
import json
import time

from google.cloud import workflows_v1
from google.cloud.workflows import executions_v1

from helper.gcp_tf_helper import retry_on_gcp_propagation

_ERROR_TEST_URL = "https://www.googleapis.com/oauth2/v3/tokeninfo"
_SUCCESS_TEST_URL = "https://www.googleapis.com/oauth2/v3/certs"


def _run_workflow(
    exec_client: executions_v1.ExecutionsClient,
    workflow_path: str,
    argument: dict,
    *,
    timeout_seconds: int = 60,
) -> executions_v1.Execution:
    execution = retry_on_gcp_propagation(
        lambda: exec_client.create_execution(
            request={
                "parent": workflow_path,
                "execution": executions_v1.Execution(argument=json.dumps(argument)),
            }
        )
    )
    deadline = time.time() + timeout_seconds
    current = execution
    while current.state in (
        executions_v1.Execution.State.ACTIVE,
        executions_v1.Execution.State.QUEUED,
    ):
        if time.time() >= deadline:
            raise TimeoutError(
                f"Workflow execution {current.name} did not finish within {timeout_seconds}s"
            )
        time.sleep(1.0)
        current = exec_client.get_execution(request={"name": current.name})
    return current


def test_check(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    workflow_name = json_input["workflow_name"]
    creds = json_input.get("credentials")

    wf_client = workflows_v1.WorkflowsClient(credentials=creds)
    exec_client = executions_v1.ExecutionsClient(credentials=creds)
    workflow_path = wf_client.workflow_path(project_id, gcp_region, workflow_name)

    def _verify_workflow_metadata():
        wf = wf_client.get_workflow(request={"name": workflow_path})
        assert wf.state == workflows_v1.Workflow.State.ACTIVE, (
            f"Expected workflow {workflow_name} to be ACTIVE, got {wf.state}"
        )
        source = wf.source_contents or ""
        for token in ("http.get", "try", "retry", "http.default_retry_predicate", "except"):
            assert token in source, (
                f"Expected workflow source_contents to include '{token}'"
            )

    retry_on_gcp_propagation(_verify_workflow_metadata, retry_assertions=True)

    # Verify non-2xx HTTP response is caught gracefully and returns structured failure payload.
    err_exec = _run_workflow(exec_client, workflow_path, {"url": _ERROR_TEST_URL})
    assert err_exec.state == executions_v1.Execution.State.SUCCEEDED, (
        f"Expected graceful SUCCEEDED execution on non-2xx HTTP response, "
        f"got state={err_exec.state}, error={err_exec.error}"
    )
    err_payload = json.loads(err_exec.result)
    assert isinstance(err_payload, dict), f"Expected JSON object result, got {err_payload!r}"
    assert err_payload.get("status") == "failed", (
        f"Expected status='failed' on non-2xx HTTP response, got {err_payload!r}"
    )
    assert err_payload.get("error_code") == 400, (
        f"Expected error_code=400 for {_ERROR_TEST_URL}, got {err_payload!r}"
    )
    assert isinstance(err_payload.get("message"), str) and len(err_payload["message"]) > 0, (
        f"Expected non-empty error message string, got {err_payload!r}"
    )

    # Verify 2xx HTTP response succeeds with structured success payload.
    ok_exec = _run_workflow(exec_client, workflow_path, {"url": _SUCCESS_TEST_URL})
    assert ok_exec.state == executions_v1.Execution.State.SUCCEEDED, (
        f"Expected SUCCEEDED execution on 2xx HTTP response, "
        f"got state={ok_exec.state}, error={ok_exec.error}"
    )
    ok_payload = json.loads(ok_exec.result)
    assert isinstance(ok_payload, dict), f"Expected JSON object result, got {ok_payload!r}"
    assert ok_payload.get("status") == "ok", (
        f"Expected status='ok' on 2xx HTTP response, got {ok_payload!r}"
    )
    assert ok_payload.get("code") == 200, (
        f"Expected code=200 for {_SUCCESS_TEST_URL}, got {ok_payload!r}"
    )

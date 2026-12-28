"""Cleanup phase: idempotent 3-stage Terraform-first cleanup."""
from google.api_core.exceptions import FailedPrecondition, NotFound
from google.cloud import workflows_v1
from google.cloud.workflows import executions_v1

from helper.gcp_tf_helper import destroy_task_infra


def test_cleanup(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    workflow_name = json_input["workflow_name"]
    creds = json_input.get("credentials")

    wf_client = workflows_v1.WorkflowsClient(credentials=creds)
    exec_client = executions_v1.ExecutionsClient(credentials=creds)
    workflow_path = wf_client.workflow_path(project_id, gcp_region, workflow_name)

    # Stage 1: Pre-destroy (cancel any still-active workflow executions before teardown).
    try:
        for ex in exec_client.list_executions(request={"parent": workflow_path}):
            if ex.state in (
                executions_v1.Execution.State.ACTIVE,
                executions_v1.Execution.State.QUEUED,
            ):
                try:
                    exec_client.cancel_execution(request={"name": ex.name})
                except (NotFound, FailedPrecondition):
                    pass
    except NotFound:
        pass

    # Stage 2: Primary Terraform-managed infrastructure teardown.
    destroy_task_infra(json_input)

    # Stage 3: Post-destroy SDK cleanup (handles student-created workflows in create tasks).
    try:
        operation = wf_client.delete_workflow(request={"name": workflow_path})
        operation.result(timeout=120)
    except NotFound:
        pass

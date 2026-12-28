"""Cleanup phase: idempotent 3-stage Terraform-first cleanup."""
from google.api_core.exceptions import NotFound
from google.cloud.logging_v2.services.config_service_v2 import ConfigServiceV2Client
from google.protobuf import field_mask_pb2

from helper.gcp_tf_helper import destroy_task_infra


def test_cleanup(json_input):
    # Stage 1: Pre-destroy (no pre-destroy runtime state required for logging exclusions).

    # Stage 2: Primary Terraform-managed infrastructure teardown.
    destroy_task_infra(json_input)

    # Stage 3: Post-destroy SDK cleanup (handles student-created exclusions in create tasks).
    project_id = json_input["project_id"]
    exclusion_name = json_input["exclusion_name"]
    creds = json_input.get("credentials")

    client = ConfigServiceV2Client(credentials=creds)
    exclusion_path = f"projects/{project_id}/exclusions/{exclusion_name}"

    try:
        client.delete_exclusion(request={"name": exclusion_path})
    except NotFound:
        pass

    # Also remove only this task's exclusion if a student added it to the _Default sink.
    default_sink_name = f"projects/{project_id}/sinks/_Default"
    try:
        sink = client.get_sink(request={"sink_name": default_sink_name})
        existing_exclusions = list(getattr(sink, "exclusions", []) or [])
        remaining = [exc for exc in existing_exclusions if exc.name != exclusion_name]
        if len(remaining) != len(existing_exclusions):
            del sink.exclusions[:]
            sink.exclusions.extend(remaining)
            update_mask = field_mask_pb2.FieldMask(paths=["exclusions"])
            client.update_sink(
                request={
                    "sink_name": default_sink_name,
                    "sink": sink,
                    "update_mask": update_mask,
                }
            )
    except NotFound:
        pass

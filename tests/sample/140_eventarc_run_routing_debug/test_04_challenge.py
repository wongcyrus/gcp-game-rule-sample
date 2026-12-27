"""Challenge phase: verify trigger & Cloud Run readiness and emit a live Cloud Storage object event."""
from google.cloud import eventarc_v1, run_v2, storage

from helper.gcp_tf_helper import retry_on_gcp_propagation

PROBE_BLOB_NAME = "eventarc-challenge-probe.txt"


def test_challenge(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    trigger_name = json_input["trigger_name"]
    service_name = json_input["service_name"]
    bucket_name = json_input["bucket_name"]
    creds = json_input.get("credentials")

    run_client = run_v2.ServicesClient(credentials=creds)
    eventarc_client = eventarc_v1.EventarcClient(credentials=creds)
    storage_client = storage.Client(project=project_id, credentials=creds)

    service_path = run_client.service_path(project_id, gcp_region, service_name)
    trigger_path = eventarc_client.trigger_path(project_id, gcp_region, trigger_name)

    def _verify_ready_and_emit_event():
        service = run_client.get_service(request={"name": service_path})
        assert (
            service.terminal_condition.state
            == run_v2.Condition.State.CONDITION_SUCCEEDED
        ), (
            f"Expected Cloud Run service {service_name} to be ready, "
            f"got state={service.terminal_condition.state}"
        )
        assert service.latest_ready_revision, (
            f"Expected Cloud Run service {service_name} to expose latest_ready_revision"
        )

        trigger = eventarc_client.get_trigger(request={"name": trigger_path})
        assert trigger.name, f"Expected Eventarc trigger {trigger_name} to exist"

        bucket = storage_client.bucket(bucket_name)
        blob = bucket.blob(PROBE_BLOB_NAME)
        blob.upload_from_string(
            "eventarc-routing-challenge-probe",
            content_type="text/plain",
        )

    retry_on_gcp_propagation(_verify_ready_and_emit_event, retry_assertions=True)

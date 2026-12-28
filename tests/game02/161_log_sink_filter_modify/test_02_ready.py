"""Ready phase: verify initial sink and Cloud Storage destination exist and are ready."""
from google.cloud import storage
from google.cloud.logging_v2.services.config_service_v2 import ConfigServiceV2Client

from helper.gcp_tf_helper import retry_on_gcp_propagation, wait_setup_ready


def test_ready(json_input):
    assert wait_setup_ready(json_input) is True

    project_id = json_input["project_id"]
    bucket_name = json_input["bucket_name"]
    sink_name = json_input["sink_name"]
    creds = json_input.get("credentials")

    storage_client = storage.Client(project=project_id, credentials=creds)
    logging_client = ConfigServiceV2Client(credentials=creds)

    def _verify_ready():
        bucket = storage_client.get_bucket(bucket_name)
        assert bucket.name == bucket_name

        sink_path = f"projects/{project_id}/sinks/{sink_name}"
        sink = logging_client.get_sink(request={"sink_name": sink_path})
        assert sink.destination == f"storage.googleapis.com/{bucket_name}"
        assert not sink.disabled
        assert sink.writer_identity

    retry_on_gcp_propagation(_verify_ready, retry_assertions=True)

"""Ready phase: verify pre-created Secret Manager secret and Pub/Sub topic."""
from google.cloud import pubsub_v1, secretmanager

from helper.gcp_tf_helper import wait_setup_ready


def _check_setup_ready(json_input):
    project_id = json_input["project_id"]
    secret_id = json_input["secret_id"]
    topic_name = json_input["topic_name"]
    creds = json_input.get("credentials")

    sm_client = secretmanager.SecretManagerServiceClient(credentials=creds)
    secret_path = f"projects/{project_id}/secrets/{secret_id}"
    secret = sm_client.get_secret(request={"name": secret_path})
    assert secret.name.endswith(f"/secrets/{secret_id}"), (
        f"Expected secret {secret_id}, got {secret.name!r}"
    )

    versions = list(sm_client.list_secret_versions(request={"parent": secret_path}))
    assert any(
        v.state == secretmanager.SecretVersion.State.ENABLED for v in versions
    ), f"Expected at least one ENABLED version on secret {secret_id}"

    publisher = pubsub_v1.PublisherClient(credentials=creds)
    topic_path = publisher.topic_path(project_id, topic_name)
    topic = publisher.get_topic(request={"topic": topic_path})
    assert topic.name == topic_path, (
        f"Expected Pub/Sub topic {topic_path}, got {topic.name!r}"
    )
    return True


def test_ready(json_input):
    assert wait_setup_ready(json_input, _check_setup_ready, timeout_seconds=120) is True

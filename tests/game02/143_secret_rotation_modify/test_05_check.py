"""Check phase: verify Secret Manager secret has 30-day rotation and Pub/Sub topic."""
from google.cloud import pubsub_v1, secretmanager

from helper.gcp_tf_helper import retry_on_gcp_propagation

EXPECTED_ROTATION_SECONDS = 2592000  # 30 days


def _duration_to_seconds(duration_obj) -> int:
    if duration_obj is None:
        return 0
    if hasattr(duration_obj, "total_seconds"):
        return int(duration_obj.total_seconds())
    return int(getattr(duration_obj, "seconds", 0))


def _timestamp_is_set(ts_obj) -> bool:
    if ts_obj is None:
        return False
    if hasattr(ts_obj, "timestamp"):
        return ts_obj.timestamp() > 0
    return getattr(ts_obj, "seconds", 0) > 0


def test_check(json_input):
    project_id = json_input["project_id"]
    secret_id = json_input["secret_id"]
    topic_name = json_input["topic_name"]
    creds = json_input.get("credentials")

    sm_client = secretmanager.SecretManagerServiceClient(credentials=creds)
    publisher = pubsub_v1.PublisherClient(credentials=creds)
    secret_path = f"projects/{project_id}/secrets/{secret_id}"
    expected_topic_path = publisher.topic_path(project_id, topic_name)

    def _verify_secret_rotation():
        topic = publisher.get_topic(request={"topic": expected_topic_path})
        assert topic.name == expected_topic_path, (
            f"Expected Pub/Sub topic {expected_topic_path}, got {topic.name!r}"
        )

        secret = sm_client.get_secret(request={"name": secret_path})

        versions = list(sm_client.list_secret_versions(request={"parent": secret_path}))
        assert any(
            v.state == secretmanager.SecretVersion.State.ENABLED for v in versions
        ), f"Expected at least one ENABLED secret version on {secret_id}"

        attached_topics = [t.name for t in secret.topics]
        matching_topics = []
        for t_name in attached_topics:
            parts = t_name.split("/")
            if (
                len(parts) == 4
                and parts[0] == "projects"
                and parts[2] == "topics"
                and parts[3] == topic_name
                and (parts[1] == project_id or parts[1].isdigit())
            ):
                matching_topics.append(t_name)

        assert matching_topics, (
            f"Expected secret {secret_id} to be linked to Pub/Sub topic "
            f"{topic_name!r}, found topics={attached_topics!r}"
        )

        rotation = secret.rotation
        assert rotation is not None, (
            f"Expected rotation configuration on secret {secret_id}"
        )

        period_seconds = _duration_to_seconds(rotation.rotation_period)
        assert period_seconds == EXPECTED_ROTATION_SECONDS, (
            f"Expected 30-day rotation period ({EXPECTED_ROTATION_SECONDS}s) on "
            f"secret {secret_id}, got {period_seconds}s"
        )

        assert _timestamp_is_set(rotation.next_rotation_time), (
            f"Expected a scheduled next_rotation_time on secret {secret_id}, "
            f"got {rotation.next_rotation_time!r}"
        )

    retry_on_gcp_propagation(_verify_secret_rotation, retry_assertions=True)

"""Check phase: verify Pub/Sub topic and attached pull subscription."""
from google.cloud import pubsub_v1

from helper.gcp_tf_helper import retry_on_gcp_propagation


def test_check(json_input):
    project_id = json_input["project_id"]
    topic_name = json_input["topic_name"]
    subscription_name = json_input["subscription_name"]
    creds = json_input.get("credentials")

    publisher = pubsub_v1.PublisherClient(credentials=creds)
    subscriber = pubsub_v1.SubscriberClient(credentials=creds)

    expected_topic_path = publisher.topic_path(project_id, topic_name)
    expected_sub_path = subscriber.subscription_path(project_id, subscription_name)

    def _verify_pubsub():
        topic = publisher.get_topic(request={"topic": expected_topic_path})
        assert topic.name == expected_topic_path, (
            f"Expected topic {expected_topic_path!r}, got {topic.name!r}"
        )

        subscription = subscriber.get_subscription(
            request={"subscription": expected_sub_path}
        )
        assert subscription.name == expected_sub_path, (
            f"Expected subscription {expected_sub_path!r}, got {subscription.name!r}"
        )
        assert subscription.topic == expected_topic_path, (
            f"Expected subscription attached to {expected_topic_path!r}, "
            f"got {subscription.topic!r}"
        )

        push_endpoint = (
            getattr(getattr(subscription, "push_config", None), "push_endpoint", "")
            or ""
        )
        assert not push_endpoint, (
            f"Expected Pull delivery type (no push_endpoint), "
            f"but got push_endpoint={push_endpoint!r}"
        )

        bq_table = (
            getattr(getattr(subscription, "bigquery_config", None), "table", "") or ""
        )
        assert not bq_table, (
            f"Expected Pull delivery type (no bigquery_config), "
            f"but got table={bq_table!r}"
        )

        gcs_bucket = (
            getattr(
                getattr(subscription, "cloud_storage_config", None), "bucket", ""
            )
            or ""
        )
        assert not gcs_bucket, (
            f"Expected Pull delivery type (no cloud_storage_config), "
            f"but got bucket={gcs_bucket!r}"
        )

    retry_on_gcp_propagation(_verify_pubsub, retry_assertions=True)

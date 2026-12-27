"""Check phase: verify Pub/Sub Avro schema, topic binding, and live JSON validation."""
import json

from google.api_core.exceptions import InvalidArgument
from google.cloud import pubsub_v1
from google.cloud.pubsub_v1.types import BatchSettings
from google.pubsub_v1.types import Encoding, Schema, SchemaView
import pytest

from helper.gcp_tf_helper import retry_on_gcp_propagation


def test_check(json_input):
    project_id = json_input["project_id"]
    schema_id = json_input["schema_id"]
    topic_name = json_input["topic_name"]
    creds = json_input.get("credentials")

    schema_client = pubsub_v1.SchemaServiceClient(credentials=creds)
    publisher = pubsub_v1.PublisherClient(
        credentials=creds,
        batch_settings=BatchSettings(max_messages=1),
    )

    schema_path = schema_client.schema_path(project_id, schema_id)
    topic_path = publisher.topic_path(project_id, topic_name)

    def _verify_schema_and_topic():
        schema = schema_client.get_schema(
            request={"name": schema_path, "view": SchemaView.FULL}
        )
        assert schema.type_ == Schema.Type.AVRO, (
            f"Expected schema {schema_id} type AVRO, got {schema.type_}"
        )

        definition = json.loads(schema.definition)
        assert definition.get("type") == "record", (
            f"Expected Avro record schema, got type={definition.get('type')!r}"
        )
        assert definition.get("name") == "OrderEvent", (
            f"Expected Avro record name 'OrderEvent', got {definition.get('name')!r}"
        )

        fields = {
            field["name"]: field["type"]
            for field in definition.get("fields", [])
            if isinstance(field, dict) and "name" in field and "type" in field
        }
        expected_fields = {
            "order_id": "string",
            "amount": "double",
            "currency": "string",
        }
        for field_name, field_type in expected_fields.items():
            assert fields.get(field_name) == field_type, (
                f"Expected field {field_name!r} of type {field_type!r}, got {fields.get(field_name)!r}"
            )

        topic = publisher.get_topic(request={"topic": topic_path})
        assert topic.schema_settings.schema == schema_path, (
            f"Expected topic {topic_name} schema {schema_path!r}, "
            f"got {topic.schema_settings.schema!r}"
        )
        assert topic.schema_settings.encoding == Encoding.JSON, (
            f"Expected topic {topic_name} encoding JSON, got {topic.schema_settings.encoding}"
        )

    retry_on_gcp_propagation(_verify_schema_and_topic, retry_assertions=True)

    valid_payload = json.dumps(
        {"order_id": "ord-1001", "amount": 49.95, "currency": "USD"}
    ).encode("utf-8")
    message_id = retry_on_gcp_propagation(
        lambda: publisher.publish(topic_path, valid_payload).result(timeout=30)
    )
    assert message_id, "Expected a non-empty Pub/Sub message ID for valid Avro JSON payload"

    invalid_payload = json.dumps(
        {"order_id": "ord-bad", "amount": "not-a-double"}
    ).encode("utf-8")
    with pytest.raises(InvalidArgument):
        publisher.publish(topic_path, invalid_payload).result(timeout=30)

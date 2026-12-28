"""Ready phase: verify pre-created Firestore database and initial misconfigured TTL policy."""
from google.cloud import firestore_admin_v1

from helper.gcp_tf_helper import wait_setup_ready

_VALID_TTL_STATES = {
    firestore_admin_v1.Field.TtlConfig.State.CREATING,
    firestore_admin_v1.Field.TtlConfig.State.ACTIVE,
}


def _check_setup_ready(json_input):
    project_id = json_input["project_id"]
    database_id = json_input["database_id"]
    collection_name = json_input["collection_name"]
    creds = json_input.get("credentials")

    client = firestore_admin_v1.FirestoreAdminClient(credentials=creds)
    db_name = client.database_path(project_id, database_id)
    db = client.get_database(name=db_name)

    assert db.type_ == type(db).DatabaseType.FIRESTORE_NATIVE, (
        f"Expected database {database_id} to be FIRESTORE_NATIVE, got {db.type_!r}"
    )

    initial_field_path = client.field_path(
        project_id, database_id, collection_name, "created_at"
    )
    initial_field = client.get_field(name=initial_field_path)
    assert initial_field.ttl_config.state in _VALID_TTL_STATES, (
        f"Expected initial misconfigured TTL policy on {collection_name}.created_at "
        f"to be CREATING or ACTIVE, got {initial_field.ttl_config.state!r}"
    )
    return True


def test_ready(json_input):
    assert wait_setup_ready(json_input, _check_setup_ready, timeout_seconds=120) is True

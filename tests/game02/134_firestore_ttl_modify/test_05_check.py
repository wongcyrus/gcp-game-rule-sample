"""Check phase: verify Firestore Native database and updated TTL policy target field."""
from google.cloud import firestore_admin_v1

from helper.gcp_tf_helper import retry_on_gcp_propagation

_VALID_TTL_STATES = {
    firestore_admin_v1.Field.TtlConfig.State.CREATING,
    firestore_admin_v1.Field.TtlConfig.State.ACTIVE,
}


def _parse_collection_and_field(field_resource_name: str) -> tuple[str, str]:
    suffix = field_resource_name.split("/collectionGroups/", 1)[-1]
    collection_id, field_id = suffix.split("/fields/", 1)
    return collection_id, field_id


def test_check(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    database_id = json_input["database_id"]
    collection_name = json_input["collection_name"]
    ttl_field = json_input["ttl_field"]
    creds = json_input.get("credentials")

    client = firestore_admin_v1.FirestoreAdminClient(credentials=creds)

    def _verify_ttl_policy():
        db_name = client.database_path(project_id, database_id)
        db = client.get_database(name=db_name)

        assert db.type_ == type(db).DatabaseType.FIRESTORE_NATIVE, (
            f"Expected database {database_id} to be FIRESTORE_NATIVE, got {db.type_!r}"
        )
        assert db.location_id.lower() == gcp_region.lower(), (
            f"Expected database {database_id} in region {gcp_region!r}, "
            f"got {db.location_id!r}"
        )

        target_path = client.field_path(
            project_id, database_id, collection_name, ttl_field
        )
        target_field = client.get_field(name=target_path)
        assert target_field.ttl_config.state in _VALID_TTL_STATES, (
            f"Expected TTL policy on {collection_name}.{ttl_field} in database "
            f"{database_id} to be CREATING or ACTIVE, got "
            f"{target_field.ttl_config.state!r}"
        )

        initial_path = client.field_path(
            project_id, database_id, collection_name, "created_at"
        )
        initial_field = client.get_field(name=initial_path)
        assert (
            initial_field.ttl_config.state
            == firestore_admin_v1.Field.TtlConfig.State.STATE_UNSPECIFIED
        ), (
            f"Expected old misconfigured TTL policy on {collection_name}.created_at "
            f"to be removed, but found state {initial_field.ttl_config.state!r}"
        )

        all_fields_parent = f"{db_name}/collectionGroups/-"
        list_request = firestore_admin_v1.ListFieldsRequest(
            parent=all_fields_parent,
            filter="ttlConfig:*",
        )
        ttl_enabled_fields = [
            _parse_collection_and_field(f.name)
            for f in client.list_fields(request=list_request)
            if f.ttl_config.state
            != firestore_admin_v1.Field.TtlConfig.State.STATE_UNSPECIFIED
        ]
        assert ttl_enabled_fields == [(collection_name, ttl_field)], (
            f"Expected only ({collection_name!r}, {ttl_field!r}) to have a TTL policy "
            f"enabled in database {database_id}, found {ttl_enabled_fields!r}"
        )

    retry_on_gcp_propagation(_verify_ttl_policy, retry_assertions=True)

"""Check phase: verify Cloud Storage bucket baseline configuration."""
from google.cloud import storage

from helper.gcp_tf_helper import retry_on_gcp_propagation


def test_check(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    bucket_name = json_input["bucket_name"]
    creds = json_input.get("credentials")

    client = storage.Client(project=project_id, credentials=creds)

    def _verify_bucket():
        bucket = client.get_bucket(bucket_name)
        assert bucket.name == bucket_name, (
            f"Expected bucket name {bucket_name!r}, got {bucket.name!r}"
        )
        assert (bucket.location_type or "").lower() == "region", (
            f"Expected location_type 'region', got {bucket.location_type!r}"
        )
        assert (bucket.location or "").lower() == gcp_region.lower(), (
            f"Expected bucket location {gcp_region!r}, got {bucket.location!r}"
        )
        assert (bucket.storage_class or "").upper() == "STANDARD", (
            f"Expected storage_class 'STANDARD', got {bucket.storage_class!r}"
        )

        iam_config = bucket.iam_configuration
        assert iam_config.uniform_bucket_level_access_enabled is True, (
            "Expected uniform bucket-level access to be enabled, "
            f"got {iam_config.uniform_bucket_level_access_enabled!r}"
        )
        assert (iam_config.public_access_prevention or "").lower() == "enforced", (
            "Expected public access prevention 'enforced', "
            f"got {iam_config.public_access_prevention!r}"
        )

    retry_on_gcp_propagation(_verify_bucket, retry_assertions=True)

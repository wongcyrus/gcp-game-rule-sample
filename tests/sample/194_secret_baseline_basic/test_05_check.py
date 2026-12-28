"""Check phase: verify Secret Manager secret, automatic replication, and enabled version payload."""
from google.cloud import secretmanager

from helper.gcp_tf_helper import retry_on_gcp_propagation


def test_check(json_input):
    project_id = json_input["project_id"]
    secret_id = json_input["secret_id"]
    expected_value = json_input["secret_value"]
    creds = json_input.get("credentials")

    client = secretmanager.SecretManagerServiceClient(credentials=creds)
    secret_path = client.secret_path(project_id, secret_id)
    latest_version_path = client.secret_version_path(project_id, secret_id, "latest")

    def _verify_secret():
        secret = client.get_secret(request={"name": secret_path})
        parsed = client.parse_secret_path(secret.name)
        assert parsed.get("secret") == secret_id, (
            f"Expected secret {secret_id!r}, got {secret.name!r}"
        )
        assert "automatic" in secret.replication and "user_managed" not in secret.replication, (
            f"Expected automatic replication policy for {secret_id!r}, "
            f"got {secret.replication!r}"
        )

        versions = list(client.list_secret_versions(request={"parent": secret_path}))
        enabled_versions = [
            v
            for v in versions
            if v.state == secretmanager.SecretVersion.State.ENABLED
        ]
        assert enabled_versions, (
            f"Expected at least one ENABLED version for secret {secret_id!r}, "
            f"found {[v.name for v in versions]}"
        )

        response = client.access_secret_version(request={"name": latest_version_path})
        actual_value = response.payload.data.decode("utf-8")
        assert actual_value == expected_value, (
            f"Expected secret payload {expected_value!r}, got {actual_value!r}"
        )

    retry_on_gcp_propagation(_verify_secret, retry_assertions=True)

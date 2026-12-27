"""Check phase: verify least-privilege Secret Manager IAM and Cloud Run secret env binding."""
from google.cloud import run_v2, secretmanager_v1

from helper.gcp_tf_helper import retry_on_gcp_propagation


def _find_env_var(containers, name: str):
    for container in containers:
        for env_var in container.env:
            if env_var.name == name:
                return env_var
    return None


def test_check(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    service_name = json_input["service_name"]
    secret_id = json_input["secret_id"]
    service_account_id = json_input["service_account_id"]
    creds = json_input.get("credentials")

    expected_sa_email = f"{service_account_id}@{project_id}.iam.gserviceaccount.com"
    expected_member = f"serviceAccount:{expected_sa_email}"

    secret_client = secretmanager_v1.SecretManagerServiceClient(credentials=creds)
    run_client = run_v2.ServicesClient(credentials=creds)
    revisions_client = run_v2.RevisionsClient(credentials=creds)

    secret_path = secret_client.secret_path(project_id, secret_id)
    service_path = run_client.service_path(project_id, gcp_region, service_name)

    def _verify_iam_and_cloud_run():
        secret_client.get_secret(request={"name": secret_path})
        policy = secret_client.get_iam_policy(request={"resource": secret_path})

        bound_roles = {
            binding.role
            for binding in policy.bindings
            if expected_member in binding.members
        }
        assert "roles/secretmanager.secretAccessor" in bound_roles, (
            f"Expected {expected_sa_email} to have 'roles/secretmanager.secretAccessor' "
            f"on secret {secret_id}, found roles={sorted(bound_roles)!r}"
        )

        disallowed_roles = {
            "roles/secretmanager.admin",
            "roles/owner",
            "roles/editor",
        }
        overprivileged = bound_roles & disallowed_roles
        assert not overprivileged, (
            f"Expected least-privilege IAM on secret {secret_id} for {expected_sa_email}; "
            f"disallowed over-privileged role(s) found: {sorted(overprivileged)!r}"
        )

        service = run_client.get_service(request={"name": service_path})
        assert (
            service.terminal_condition.state
            == run_v2.Condition.State.CONDITION_SUCCEEDED
        ), (
            f"Expected Cloud Run service {service_name} to be healthy, "
            f"got state={service.terminal_condition.state} "
            f"message={service.terminal_condition.message!r}"
        )
        assert service.latest_ready_revision, (
            f"Expected Cloud Run service {service_name} to have a ready revision"
        )
        assert service.template.service_account == expected_sa_email, (
            f"Expected Cloud Run service {service_name} runtime service account "
            f"{expected_sa_email!r}, got {service.template.service_account!r}"
        )

        env_var = _find_env_var(service.template.containers, "APP_API_KEY")
        assert env_var is not None, (
            f"Expected environment variable 'APP_API_KEY' on Cloud Run service {service_name}"
        )
        assert not env_var.value, (
            "Expected 'APP_API_KEY' to reference Secret Manager instead of a plaintext value"
        )
        assert env_var.value_source and env_var.value_source.secret_key_ref, (
            "Expected 'APP_API_KEY' to configure value_source.secret_key_ref"
        )
        secret_ref = env_var.value_source.secret_key_ref
        assert secret_ref.secret == secret_id or secret_ref.secret.endswith(
            f"/secrets/{secret_id}"
        ), (
            f"Expected 'APP_API_KEY' to reference secret {secret_id!r}, "
            f"got {secret_ref.secret!r}"
        )
        assert secret_ref.version == "latest", (
            f"Expected 'APP_API_KEY' secret version 'latest', got {secret_ref.version!r}"
        )

        revision = revisions_client.get_revision(
            request={"name": service.latest_ready_revision}
        )
        assert revision.service_account == expected_sa_email, (
            f"Expected active revision {revision.name} service account "
            f"{expected_sa_email!r}, got {revision.service_account!r}"
        )
        rev_env = _find_env_var(revision.containers, "APP_API_KEY")
        assert rev_env is not None and rev_env.value_source.secret_key_ref.version == "latest", (
            f"Expected active revision {revision.name} to mount 'APP_API_KEY' from secret "
            f"{secret_id!r} version 'latest'"
        )

    retry_on_gcp_propagation(_verify_iam_and_cloud_run, retry_assertions=True)

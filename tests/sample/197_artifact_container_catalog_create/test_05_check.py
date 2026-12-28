"""Check phase: verify Artifact Registry Docker repository baseline configuration."""
from google.cloud import artifactregistry_v1

from helper.gcp_tf_helper import retry_on_gcp_propagation


def test_check(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    repository_id = json_input["repository_id"]
    creds = json_input.get("credentials")

    client = artifactregistry_v1.ArtifactRegistryClient(credentials=creds)
    expected_name = client.repository_path(project_id, gcp_region, repository_id)

    def _verify_repository():
        repo = client.get_repository(name=expected_name)
        assert repo.name == expected_name, (
            f"Expected repository resource name {expected_name!r}, got {repo.name!r}"
        )

        repo_format = getattr(repo, "format_", None)
        if repo_format is None:
            repo_format = getattr(repo, "format", None)

        assert repo_format == artifactregistry_v1.Repository.Format.DOCKER, (
            "Expected repository format 'DOCKER', "
            f"got {getattr(repo_format, 'name', repo_format)!r}"
        )

        assert repo.mode == artifactregistry_v1.Repository.Mode.STANDARD_REPOSITORY, (
            "Expected repository mode 'STANDARD_REPOSITORY', "
            f"got {getattr(repo.mode, 'name', repo.mode)!r}"
        )

    retry_on_gcp_propagation(_verify_repository, retry_assertions=True)

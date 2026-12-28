"""Check phase: verify Artifact Registry Docker remote repository configured for Docker Hub."""
from google.cloud import artifactregistry_v1

from helper.gcp_tf_helper import retry_on_gcp_propagation


def test_check(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    repository_id = json_input["repository_id"]
    creds = json_input.get("credentials")

    client = artifactregistry_v1.ArtifactRegistryClient(credentials=creds)
    repo_name = (
        f"projects/{project_id}/locations/{gcp_region}/repositories/{repository_id}"
    )

    def _verify_remote_repository():
        repo = client.get_repository(name=repo_name)

        repo_format = getattr(repo, "format_", getattr(repo, "format", None))
        assert repo_format == artifactregistry_v1.Repository.Format.DOCKER, (
            f"Expected repository {repository_id} to have format DOCKER, got {repo_format!r}"
        )

        assert repo.mode == artifactregistry_v1.Repository.Mode.REMOTE_REPOSITORY, (
            f"Expected repository {repository_id} to have mode REMOTE_REPOSITORY, "
            f"got {repo.mode!r}"
        )

        remote_cfg = repo.remote_repository_config
        assert remote_cfg is not None, (
            f"Expected remote_repository_config to be set on {repository_id}"
        )

        docker_cfg = remote_cfg.docker_repository
        assert docker_cfg is not None, (
            f"Expected remote_repository_config.docker_repository to be set on {repository_id}"
        )

        expected_public_repo = (
            artifactregistry_v1.RemoteRepositoryConfig.DockerRepository.PublicRepository.DOCKER_HUB
        )
        assert docker_cfg.public_repository == expected_public_repo, (
            f"Expected remote Docker upstream public_repository to be DOCKER_HUB "
            f"({expected_public_repo!r}), got {docker_cfg.public_repository!r}"
        )

    retry_on_gcp_propagation(_verify_remote_repository, retry_assertions=True)

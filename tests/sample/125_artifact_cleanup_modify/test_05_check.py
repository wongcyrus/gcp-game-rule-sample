"""Check phase: verify Artifact Registry repository cleanup policies and dry-run mode."""
from google.cloud import artifactregistry_v1

from helper.gcp_tf_helper import retry_on_gcp_propagation

SECONDS_PER_DAY = 86400
EXPECTED_KEEP_NEWER_SECONDS = 30 * SECONDS_PER_DAY
EXPECTED_DELETE_OLDER_SECONDS = 7 * SECONDS_PER_DAY


def _duration_seconds(dur) -> int | None:
    if dur is None:
        return None
    if hasattr(dur, "total_seconds"):
        secs = int(dur.total_seconds())
        return secs if secs > 0 else None
    if hasattr(dur, "seconds"):
        secs = int(dur.seconds)
        return secs if secs > 0 else None
    return None


def test_check(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    repository_id = json_input["repository_id"]
    creds = json_input.get("credentials")

    client = artifactregistry_v1.ArtifactRegistryClient(credentials=creds)
    repo_name = (
        f"projects/{project_id}/locations/{gcp_region}/repositories/{repository_id}"
    )

    def _verify_cleanup_policies():
        repo = client.get_repository(name=repo_name)

        repo_format = getattr(repo, "format_", getattr(repo, "format", None))
        assert repo_format == artifactregistry_v1.Repository.Format.DOCKER, (
            f"Expected repository {repository_id} to have format DOCKER, got {repo_format!r}"
        )
        assert repo.cleanup_policy_dry_run is False, (
            f"Expected cleanup_policy_dry_run to be disabled (False) on {repository_id}, "
            f"got {repo.cleanup_policy_dry_run!r}"
        )

        policies = dict(repo.cleanup_policies)
        assert policies, f"Expected cleanup policies to be configured on {repository_id}"

        keep_tagged_30d = []
        delete_untagged_7d = []
        unexpected_delete_policies = []

        action_enum = artifactregistry_v1.CleanupPolicy.Action
        tag_state_enum = artifactregistry_v1.CleanupPolicyCondition.TagState

        for policy_id, policy in policies.items():
            cond = policy.condition
            tag_state = cond.tag_state if cond is not None else tag_state_enum.TAG_STATE_UNSPECIFIED
            older_secs = _duration_seconds(cond.older_than) if cond is not None else None
            newer_secs = _duration_seconds(cond.newer_than) if cond is not None else None

            if policy.action == action_enum.KEEP:
                if (
                    tag_state == tag_state_enum.TAGGED
                    and newer_secs == EXPECTED_KEEP_NEWER_SECONDS
                    and older_secs is None
                ):
                    keep_tagged_30d.append(policy_id)
            elif policy.action == action_enum.DELETE:
                if (
                    tag_state == tag_state_enum.UNTAGGED
                    and older_secs == EXPECTED_DELETE_OLDER_SECONDS
                    and newer_secs is None
                ):
                    delete_untagged_7d.append(policy_id)
                else:
                    unexpected_delete_policies.append(
                        {
                            "id": policy_id,
                            "tag_state": str(tag_state),
                            "older_than_seconds": older_secs,
                            "newer_than_seconds": newer_secs,
                        }
                    )

        assert keep_tagged_30d, (
            f"Expected a KEEP cleanup policy on {repository_id} for TAGGED images "
            f"newer than 30 days ({EXPECTED_KEEP_NEWER_SECONDS}s); found policies={list(policies.keys())!r}"
        )
        assert delete_untagged_7d, (
            f"Expected a DELETE cleanup policy on {repository_id} for UNTAGGED images "
            f"older than 7 days ({EXPECTED_DELETE_OLDER_SECONDS}s); found policies={list(policies.keys())!r}"
        )
        assert not unexpected_delete_policies, (
            f"Found unexpected or overly broad DELETE cleanup policies on {repository_id}: "
            f"{unexpected_delete_policies!r}"
        )

    retry_on_gcp_propagation(_verify_cleanup_policies, retry_assertions=True)

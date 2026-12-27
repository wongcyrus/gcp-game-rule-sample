# Artifact Registry Cleanup Policy Rules

## Scenario
Your team stores container images in the Artifact Registry Docker repository `{{repository_id}}` (located in region `{{gcp_region}}` of project `{{project_id}}`). During initial provisioning, an overly aggressive cleanup policy was configured that deletes **all** images—including tagged release artifacts—after just 1 day. You need to inspect the repository's cleanup policy configuration and replace the aggressive rule with safe retention and cleanup rules.

## Requirements
1. Inspect the existing cleanup policy configuration on Artifact Registry repository `{{repository_id}}` in region `{{gcp_region}}` of project `{{project_id}}`.
2. Remove the overly aggressive rule that deletes images of any tag state older than 1 day.
3. Add a **Keep** cleanup policy that preserves **tagged** images newer than **30 days**.
4. Add a **Delete** cleanup policy that automatically deletes **untagged** images older than **7 days**.
5. Ensure cleanup **Dry run** is disabled (active **Delete artifacts** mode) so the policies are enforced.

## Success Criteria
- Repository `{{repository_id}}` exists in region `{{gcp_region}}` of project `{{project_id}}` with format `DOCKER` and **Dry run** disabled.
- A **Keep** policy is active for **tagged** images newer than **30 days** (`2592000s`).
- A **Delete** policy is active for **untagged** images older than **7 days** (`604800s`).
- No overly broad **Delete** rules targeting `ANY` or `TAGGED` images remain on the repository.

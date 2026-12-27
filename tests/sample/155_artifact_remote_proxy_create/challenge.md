# Artifact Registry Remote Repository Proxy

## Scenario
Your engineering team wants to pull public container images from Docker Hub reliably without repeatedly hitting external network bottlenecks or unauthenticated upstream rate limits. Provision a new Artifact Registry Docker repository named `{{repository_id}}` in region `{{gcp_region}}` of project `{{project_id}}` configured in **Remote** mode as a pull-through caching proxy for **Docker Hub**.

## Requirements
1. Create a new Artifact Registry repository named `{{repository_id}}` in region `{{gcp_region}}` of project `{{project_id}}`.
2. Configure the repository format as **Docker** (`DOCKER`).
3. Set the repository mode to **Remote** (`REMOTE_REPOSITORY`).
4. Configure the remote repository upstream source to point to the **Docker Hub** public repository (`DOCKER_HUB`).

## Success Criteria
- Artifact Registry repository `{{repository_id}}` exists in region `{{gcp_region}}` of project `{{project_id}}`.
- The repository format is `DOCKER` and its mode is `REMOTE_REPOSITORY`.
- The remote repository configuration specifies `DOCKER_HUB` as its public Docker upstream source.

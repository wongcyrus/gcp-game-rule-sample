# Artifact Registry Container Catalog

## Scenario

Your platform engineering team needs a centralized, regional container image catalog in project `{{project_id}}` to store internal Docker images before deploying workloads.

## Target Configuration

Provision a new Google Cloud Artifact Registry repository with the following settings:

- **Project**: `{{project_id}}`
- **Repository name**: `{{repository_id}}`
- **Format**: Docker
- **Mode**: Standard
- **Location type**: Region
- **Location**: `{{gcp_region}}`

## Success Criteria

Your submission passes when all of the following are verified:

1. Artifact Registry repository `{{repository_id}}` exists in project `{{project_id}}` under region `{{gcp_region}}`.
2. The repository package format is configured as **Docker**.
3. The repository mode is configured as **Standard**.

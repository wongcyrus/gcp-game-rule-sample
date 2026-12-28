# Secret Manager Baseline Secret

## Scenario

Your application team needs a centralized, managed secret in project `{{project_id}}` to store a baseline configuration token. Provision a new Google Cloud Secret Manager secret with automatic replication and add an initial enabled secret version containing the required plaintext value.

## Target Configuration

Create the following Secret Manager resource in project `{{project_id}}`:

- **Project**: `{{project_id}}`
- **Secret name**: `{{secret_id}}`
- **Replication policy**: Automatic
- **Initial secret version value**: `{{secret_value}}`
- **Version state**: Enabled

## Success Criteria

Your submission passes when all of the following are verified:

1. Secret `{{secret_id}}` exists in project `{{project_id}}`.
2. Secret `{{secret_id}}` uses the **Automatic** replication policy.
3. Secret `{{secret_id}}` has an **Enabled** secret version whose plaintext payload matches `{{secret_value}}`.

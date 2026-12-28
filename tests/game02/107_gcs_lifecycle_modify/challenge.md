# Cloud Storage Lifecycle Transition Rules

## Scenario
Your team stores application artifacts and versioned backups in the Cloud Storage bucket `{{bucket_name}}` (located in region `{{gcp_region}}` of project `{{project_id}}`). Object Versioning is enabled on the bucket, and an initial Object Lifecycle Management rule was configured during provisioning, but it does not match your team's cost-optimization and retention policy. You need to inspect the existing lifecycle rules on `{{bucket_name}}` and update them to match the target policy.

## Requirements
1. Inspect the existing Object Lifecycle Management configuration on bucket `{{bucket_name}}` in project `{{project_id}}` (`{{gcp_region}}`).
2. Update the storage-class transition rule so objects older than **30 days** automatically transition to **Nearline** storage (`NEARLINE`) instead of the current configuration.
3. Add a lifecycle deletion rule that automatically deletes **noncurrent object versions** older than **90 days** (`daysSinceNoncurrentTime = 90`).
4. Keep **Object Versioning** enabled on bucket `{{bucket_name}}`.

## Success Criteria
- Bucket `{{bucket_name}}` exists in project `{{project_id}}` with Object Versioning enabled.
- Bucket `{{bucket_name}}` has an active lifecycle rule that transitions objects at **30 days** of age to **Nearline** (`NEARLINE`) storage (with no outdated or conflicting storage-class transition rules remaining).
- Bucket `{{bucket_name}}` has an active lifecycle rule that **deletes** noncurrent object versions **90 days** after becoming noncurrent (without deleting live objects).

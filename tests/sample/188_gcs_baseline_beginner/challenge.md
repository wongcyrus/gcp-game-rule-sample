# Cloud Storage Bucket Baseline Configuration

## Scenario

Your team needs a foundational Google Cloud Storage bucket in project `{{project_id}}` to store internal application assets. Before any data is uploaded, the bucket must meet the organization's cloud security and regional placement baselines.

## Target Configuration

Create a new Cloud Storage bucket with the following settings:

- **Project**: `{{project_id}}`
- **Bucket name**: `{{bucket_name}}`
- **Location type**: Region
- **Location**: `{{gcp_region}}`
- **Default storage class**: Standard
- **Access control**: Uniform (uniform bucket-level access enabled)
- **Public access prevention**: Enforced

## Success Criteria

Your submission passes when all of the following are verified:

1. Bucket `{{bucket_name}}` exists in project `{{project_id}}`.
2. The bucket is configured as a regional bucket in `{{gcp_region}}` with the **Standard** storage class.
3. **Uniform bucket-level access** is enabled on the bucket.
4. **Public access prevention** is set to **Enforced**.

# Google Cloud Artifact Registry Cleanup Policies

## Overview
Container registries accumulate large volumes of unused image layers, superseded builds, and untagged manifests over time. **Artifact Registry cleanup policies** let you define declarative rules on a repository to automatically retain important artifacts and purge stale ones, reducing storage costs without manual scripts.

## How Cleanup Policies Work
Each repository can hold multiple cleanup policies, and each policy specifies an **action** and a **condition**:

1. **Actions**:
   - **Keep (`KEEP`)**: Protects matching artifact versions from deletion. **Keep policies always take precedence over Delete policies** when an artifact matches both.
   - **Delete (`DELETE`)**: Marks matching artifact versions for automatic deletion during scheduled cleanup runs.

2. **Conditions**:
   - **Conditional rules** filter artifacts using metadata attributes:
     - **Tag state**: `TAGGED` (images with at least one tag), `UNTAGGED` (dangling/digest-only manifests), or `ANY`.
     - **Age thresholds**: `older_than` (e.g., `7d` / `604800s`) and `newer_than` (e.g., `30d` / `2592000s`).
     - **Prefix filters**: `tag_prefixes`, `package_name_prefixes`, and `version_name_prefixes`.
   - **Most recent versions rules** keep a fixed count (`keep_count`) of the newest versions per package.

## Safe Retention Patterns for Docker Repositories
When designing cleanup policies for container images, avoid broad `DELETE` rules with `tag_state = ANY` unless paired with strict `KEEP` protections:
- **Target untagged manifests for deletion**: CI/CD pipelines frequently push new digests to floating tags (such as `latest` or `staging`), leaving older manifests untagged. A `DELETE` rule scoped to `UNTAGGED` images older than 7 days (`604800s`) reclaims orphaned layers safely.
- **Explicitly protect tagged releases**: Adding a `KEEP` rule for `TAGGED` images newer than 30 days (`2592000s`) provides defense-in-depth so active releases are never removed even if additional cleanup rules are introduced later.

## Dry Run vs. Active Deletion
Artifact Registry supports a **Dry run** mode on repository cleanup policies:
- When **Dry run** is enabled, Artifact Registry evaluates rules and logs which versions *would* be deleted in Cloud Logging without actually removing any artifacts.
- When **Dry run** is disabled (**Delete artifacts** mode), Artifact Registry executes scheduled deletions automatically on matching artifacts. Always validate new policies in dry-run mode on production repositories before activating deletion.

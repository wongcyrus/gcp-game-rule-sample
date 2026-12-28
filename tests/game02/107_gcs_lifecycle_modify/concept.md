# Google Cloud Storage Object Lifecycle Management

## Overview
Google Cloud Storage (GCS) **Object Lifecycle Management** lets you automate transitions between storage classes and schedule object deletion based on metadata conditions. Instead of manually moving aging files or purging old object versions, you attach a declarative list of lifecycle rules directly to a bucket.

## Storage Classes and Cost Tiering
Cloud Storage provides four primary storage classes optimized for different access frequencies and minimum storage durations:

| Storage Class | Typical Use Case | Minimum Storage Duration |
|---|---|---|
| **Standard** | Hot data accessed frequently or stored briefly | None |
| **Nearline** | Data accessed less than once a month (backups, recent logs) | 30 days |
| **Coldline** | Data accessed less than once a quarter (archival analytics) | 90 days |
| **Archive** | Long-term archival data accessed less than once a year | 365 days |

Transitioning objects from **Standard** to **Nearline** after 30 days lowers at-rest storage costs while keeping data immediately accessible with millisecond latency when needed.

## Anatomy of a Lifecycle Rule
Each lifecycle rule consists of two parts:
1. **Action**: What Cloud Storage does when all conditions in the rule match:
   - `SetStorageClass`: Changes an object's storage class (for example, to `NEARLINE`, `COLDLINE`, or `ARCHIVE`).
   - `Delete`: Permanently deletes matching objects or noncurrent versions.
2. **Condition(s)**: Metadata predicates evaluated against each object (all specified conditions in a single rule are combined with logical **AND**):
   - **Age (`age`)**: Number of days since the object was created.
   - **Days since becoming noncurrent (`daysSinceNoncurrentTime`)**: Number of days since an object version was overwritten or deleted in a bucket with Object Versioning enabled.
   - **Number of newer versions (`numNewerVersions`)**: Minimum number of newer versions that must exist before an older noncurrent version matches.
   - **Live state (`isLive`)**: Restricts matching to live objects (`true`) or noncurrent versions (`false`).

## Managing Noncurrent Versions Safely
When **Object Versioning** is enabled, overwriting or deleting a live object preserves the previous copy as a **noncurrent version**. While this protects against accidental deletion or corruption, retaining every noncurrent version forever increases storage costs.

To separate retention of active data from cleanup of historical versions:
- Use `age` on a `SetStorageClass` rule to tier objects down to lower-cost classes such as Nearline.
- Use `daysSinceNoncurrentTime` (without `age`) on a `Delete` rule so live objects are never deleted, and only superseded versions are purged after the retention window expires.

## Asynchronous Evaluation
Cloud Storage evaluates lifecycle rules asynchronously in the background. After you add or modify a lifecycle policy on a bucket, it can take up to **24 hours** for Cloud Storage to execute the matching transitions or deletions on existing objects.

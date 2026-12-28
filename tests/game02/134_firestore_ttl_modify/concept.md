# Firestore Time-to-Live (TTL) Policies

## Overview
**Firestore Time-to-Live (TTL)** lets you automatically expire and delete stale documents from a Firestore database without writing custom Cloud Scheduler jobs, batch scripts, or background cleanup workers. By designating a `Timestamp` field on a collection group as a TTL field, Firestore continuously identifies documents whose timestamp has passed and purges them in the background.

## How TTL Works in Firestore
A Firestore TTL policy is attached to a **(collection group, field)** pair inside a specific Firestore database:
- **Collection group**: Matches all collections with that ID across the database (including top-level collections and matching subcollections).
- **Timestamp field**: The document property containing the expiration time. Only documents where this field holds a Firestore `Timestamp` value are eligible for automatic deletion. Documents missing the field or storing a non-Timestamp type (such as a string or integer) are ignored by TTL.

## TTL Policy Lifecycle States
When you create or delete a TTL policy, Firestore updates metadata and single-field index configurations asynchronously:
1. **Creating (`CREATING`)**: Firestore is initializing the internal TTL index and scanning existing documents. New or modified documents with an expired timestamp begin entering the expiration pipeline.
2. **Active (`ACTIVE`)**: The TTL policy is fully initialized and actively purging expired documents.
3. **Needs Repair (`NEEDS_REPAIR`)**: Indicates an error state that requires recreating or repairing the policy.

Because TTL deletion is asynchronous, expired documents are typically deleted within **24 hours** of their expiration timestamp, and TTL deletions do not trigger immediate synchronous client guarantees.

## Updating or Replacing a Misconfigured TTL Policy
A TTL policy's target field name is immutable once created. If a TTL policy points to the wrong field (for example, a document creation timestamp instead of an explicit expiration timestamp):
1. **Delete** the incorrect TTL policy first to prevent unintended document deletions once timestamps age out.
2. **Create** a new TTL policy targeting the intended expiration timestamp field.

## Best Practices
- **Use a dedicated expiration field** (such as `expire_at`) rather than `created_at` or `updated_at`, so applications can adjust a document's lifetime per record without changing the database policy.
- **Filter expired documents in queries** when strict expiration semantics are required, since there can be a short delay between the timestamp passing and the background purge completing.
- **Keep TTL indexes minimal**: Enable TTL only on collections that actually hold ephemeral data (sessions, caches, temporary tokens, or audit logs).

# Firestore Ephemeral Sessions TTL Policy

## Scenario
Your application stores short-lived user session documents in a Firestore Native database named `{{database_id}}` (in region `{{gcp_region}}` of project `{{project_id}}`). Each session document in the `{{collection_name}}` collection includes a timestamp field named `{{ttl_field}}` that marks when the session should expire. However, the existing Time-to-Live (TTL) policy on `{{collection_name}}` was configured against the wrong timestamp field, risking premature deletion of active sessions.

## Requirements
1. Inspect the pre-created Firestore Native database `{{database_id}}` in project `{{project_id}}` (`{{gcp_region}}`).
2. Identify and remove the misconfigured TTL policy currently attached to the `{{collection_name}}` collection.
3. Configure a Firestore TTL policy on the `{{collection_name}}` collection group targeting the `{{ttl_field}}` field.
4. Ensure no other TTL policies remain active on `{{database_id}}`.

## Success Criteria
- Firestore Native database `{{database_id}}` exists in region `{{gcp_region}}` of project `{{project_id}}`.
- Collection group `{{collection_name}}` has a TTL policy enabled on field `{{ttl_field}}` (status **Creating** or **Active**).
- The previously misconfigured TTL policy has been removed, and `{{ttl_field}}` on `{{collection_name}}` is the only TTL-enabled field in database `{{database_id}}`.

# Eventarc Cloud Run Event Routing

## Overview
**Google Cloud Eventarc** enables event-driven architectures by asynchronously routing events from Google Cloud sources (such as Cloud Storage, Pub/Sub, and Cloud Audit Logs) or custom publishers to targets such as **Cloud Run**, **Workflows**, and **GKE** using the open **CloudEvents** specification.

## How Eventarc Routing Works
An Eventarc trigger connects three core components:
1. **Event Filters (Matching Criteria)**: Key-value attributes that determine which events the trigger captures.
   - Every trigger requires a `type` attribute identifying the exact CloudEvent type (for example, `google.cloud.storage.object.v1.finalized` when a Cloud Storage object is created/overwritten, or `google.cloud.storage.object.v1.deleted` when an object is deleted).
   - Additional attributes narrow the scope, such as `bucket` for Cloud Storage triggers or `serviceName` / `methodName` for Cloud Audit Logs triggers.
2. **Transport Layer**: Eventarc uses Cloud Pub/Sub under the hood to buffer, retry, and reliably deliver matched events to the destination.
3. **Destination & HTTP Path Mapping**: For Cloud Run targets, Eventarc delivers CloudEvents via authenticated HTTP `POST` requests. You can specify a custom relative **URL path** (for example, `/events` or `/webhooks/storage`) so a single Cloud Run service can handle multiple event routes cleanly.

## Common Misconfigurations and Troubleshooting
- **Incorrect Event Type Filter**: Choosing a mismatched `type` (such as `deleted` or `metadataUpdated` instead of `finalized`) causes events to be silently ignored because the filter never matches object creation events.
- **Wrong Destination URL Path**: Sending events to `/` when the application listens on a dedicated route (like `/events`) can route requests to the wrong handler or return `404 Not Found`.
- **Missing Invoker Permissions**: Eventarc authenticates HTTP pushes to Cloud Run using the trigger's configured service account via OIDC tokens. That service account must hold **Cloud Run Invoker** (`roles/run.invoker`) on the target Cloud Run service, and the Cloud Storage service agent must hold **Pub/Sub Publisher** (`roles/pubsub.publisher`) to publish bucket notifications.

# Google Cloud Secret Manager Rotation and Pub/Sub Notifications

## Overview
Google Cloud **Secret Manager** stores sensitive data such as API keys, database passwords, and certificates as immutable **secret versions** under a logical **secret** resource. Rotating credentials regularly reduces the blast radius of a leaked secret and satisfies security and compliance policies.

Secret Manager supports **rotation schedules** paired with **Pub/Sub event notifications** so your rotation automation runs reliably without storing cron schedules separately.

## How Secret Rotation Works in Secret Manager
Secret Manager does **not** automatically invent or overwrite your downstream application credentials on its own. Instead, it acts as the **scheduler and event emitter**:
1. You configure one or more **Pub/Sub notification topics** on the secret.
2. You define a **rotation schedule** consisting of:
   - **Rotation period**: How often Secret Manager emits a rotation notification (for example, `2592000s` for 30 days).
   - **Next rotation time**: The UTC timestamp when the next `SECRET_ROTATE` notification should be published.
3. When `next_rotation_time` arrives, Secret Manager publishes a `SECRET_ROTATE` message to the configured Pub/Sub topic(s) and automatically advances `next_rotation_time` by `rotation_period`.
4. A subscriber—such as a Cloud Run service or Cloud Function—receives the Pub/Sub message, generates the new credential in the target system, adds a new **secret version** to Secret Manager, and disables or destroys older versions once applications finish migrating.

## Required IAM Permissions for Pub/Sub Notifications
To publish rotation and lifecycle notifications (`SECRET_ROTATE`, `SECRET_VERSION_ADD`, `SECRET_UPDATE`, etc.), the **Secret Manager Service Agent** (`service-<PROJECT_NUMBER>@gcp-sa-secretmanager.iam.gserviceaccount.com`) must hold the **Pub/Sub Publisher** (`roles/pubsub.publisher`) role on the target Pub/Sub topic.

## Best Practices
- **Always validate rotation periods against downstream TTLs**: Secret Manager enforces a minimum `rotation_period` of 1 hour (`3600s`) and requires `next_rotation_time` to be at least 5 minutes in the future when set.
- **Avoid overwriting existing versions**: Always add a new secret version during rotation so active workloads can drain gracefully before older versions are disabled.
- **Keep notification topics decoupled**: Subscribe an idempotent rotation handler (such as a Cloud Run service triggered via Pub/Sub push or Eventarc) that verifies the `eventType` attribute (`SECRET_ROTATE`) before rotating credentials.

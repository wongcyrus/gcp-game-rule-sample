# Secret Manager Automatic Rotation Configuration

## Scenario
Your team stores an application credential in the Secret Manager secret `{{secret_id}}` in project `{{project_id}}`, and a Pub/Sub topic `{{topic_name}}` has already been provisioned to receive rotation event notifications. However, the secret currently lacks an active rotation schedule and is not linked to any notification topic. You need to inspect `{{secret_id}}` and configure automated 30-day secret rotation.

## Requirements
1. Inspect the existing Secret Manager secret `{{secret_id}}` in project `{{project_id}}`.
2. Link the designated Pub/Sub notification topic `{{topic_name}}` (`projects/{{project_id}}/topics/{{topic_name}}`) to secret `{{secret_id}}`.
3. Enable an automatic rotation schedule on secret `{{secret_id}}` with a **rotation period of 30 days** (`2592000s`) and a valid scheduled **next rotation time** in the future.
4. Keep the existing enabled secret version intact.

## Success Criteria
- Secret `{{secret_id}}` exists in project `{{project_id}}` with an active (enabled) secret version.
- Pub/Sub topic `{{topic_name}}` is attached to secret `{{secret_id}}` as a notification topic.
- Secret `{{secret_id}}` has an active rotation schedule with a **30-day** (`2592000` seconds) rotation period and a scheduled future next rotation timestamp.

# Pub/Sub Dead-Letter Topic Routing Debug

## Diagnosis
Subscription `{{subscription_name}}` (attached to primary topic `{{topic_name}}` in project `{{project_id}}`) currently has two dead-letter policy misconfigurations:
1. Its **Dead-letter topic** is pointed at `{{legacy_topic_name}}` instead of the pipeline's intended dead-letter topic `{{dlq_topic_name}}` (where `{{dlq_subscription_name}}` is listening).
2. Its **Maximum delivery attempts** is set to `100` instead of the required threshold of `5`, delaying dead-letter isolation well beyond the allowed retry window.

Note that the required Pub/Sub service agent IAM permissions on `{{dlq_topic_name}}` and `{{subscription_name}}` are already in place—only the subscription's dead-letter policy settings need to be corrected.

## Step-by-Step Guide (Google Cloud Console)

1. **Open the Misconfigured Pub/Sub Subscription**
   - Sign in to the Google Cloud Console and verify that project `{{project_id}}` is selected in the top project switcher.
   - Open the navigation menu (**☰**) and go to **Pub/Sub** > **Subscriptions** (or search for **Pub/Sub** in the top search bar).
   - Click on subscription `{{subscription_name}}` (whose topic is `{{topic_name}}`) to open its details page.

2. **Fix the Dead-Letter Topic Path and Delivery Attempt Limit**
   - Click **Edit** at the top of the subscription details page.
   - Scroll down to the **Dead lettering** section (confirm **Enable dead lettering** is checked).
   - Under **Select a dead letter topic**, open the dropdown and select `{{dlq_topic_name}}` (replacing `{{legacy_topic_name}}`).
   - Under **Maximum delivery attempts**, replace the current value (`100`) with `5` (valid Pub/Sub limits are between `5` and `100`).
   - Leave the remaining subscription settings unchanged and click **Update** at the bottom of the page.

3. **Confirm the Dead-Letter Subscription Attachment**
   - In the left navigation menu under **Pub/Sub**, click **Topics**, then select `{{dlq_topic_name}}`.
   - Open the **Subscriptions** tab and confirm `{{dlq_subscription_name}}` is listed under `{{dlq_topic_name}}`.

## Verify Before Submitting

1. **Verify the Subscription Dead-Letter Policy**
   - Return to **Pub/Sub** > **Subscriptions** and click `{{subscription_name}}`.
   - On the **Details** tab, confirm:
     - **Topic name** is `projects/{{project_id}}/topics/{{topic_name}}`.
     - **Dead-letter topic** is `projects/{{project_id}}/topics/{{dlq_topic_name}}` (not `{{legacy_topic_name}}`).
     - **Maximum delivery attempts** is `5`.
   - Confirm no permission warning banner indicates missing publisher/subscriber roles for the Pub/Sub service account.

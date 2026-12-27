# Pub/Sub Subscription Message Filtering Debug

## Diagnosis
Pull subscription `{{subscription_name}}` (attached to topic `{{topic_name}}` in project `{{project_id}}`) currently has an incorrect **Subscription filter**: `attributes.level = "critical"`. This causes two problems:
1. It evaluates the wrong attribute key (`level` instead of `severity`).
2. It uses lowercase `"critical"` instead of uppercase `"CRITICAL"`, and Pub/Sub attribute string comparisons are case-sensitive.

Because incoming critical alerts carry `severity="CRITICAL"`, none of them match the filter, so Pub/Sub automatically acknowledges and discards them. Furthermore, in Google Cloud Pub/Sub, a subscription's **Subscription filter** is immutable after creation and cannot be edited in place—you must delete `{{subscription_name}}` and recreate it with the same Subscription ID and the corrected filter.

## Step-by-Step Guide (Google Cloud Console)

1. **Inspect the Misconfigured Pub/Sub Subscription**
   - Sign in to the Google Cloud Console and verify that project `{{project_id}}` is selected in the top project switcher.
   - Open the navigation menu (**☰**) and go to **Pub/Sub** > **Subscriptions** (or search for **Pub/Sub** in the top search bar).
   - Click `{{subscription_name}}` to open its details page.
   - On the **Details** tab, confirm that **Topic name** is `projects/{{project_id}}/topics/{{topic_name}}`, **Delivery type** is **Pull**, **Acknowledgment deadline** is `10` seconds, and **Subscription filter** shows the broken expression `attributes.level = "critical"`.

2. **Delete the Misconfigured Subscription**
   - Because Pub/Sub subscription filters cannot be modified after creation, click **Delete** at the top of the `{{subscription_name}}` details page.
   - In the confirmation dialog, confirm deletion of `{{subscription_name}}`.

3. **Recreate the Subscription with the Corrected Filter**
   - On the **Pub/Sub** > **Subscriptions** page, click **Create subscription**.
   - In **Subscription ID**, enter `{{subscription_name}}`.
   - Under **Select a Cloud Pub/Sub topic**, choose `{{topic_name}}` (`projects/{{project_id}}/topics/{{topic_name}}`).
   - Under **Delivery type**, leave **Pull** selected.
   - Under **Acknowledgment deadline**, set `10` seconds.
   - Expand the **Subscription filter** section and enter the exact filter expression:
     `attributes.severity = "CRITICAL"`
   - Leave the remaining settings at their defaults and click **Create**.

## Verify Before Submitting

1. **Verify the Subscription Details and Filter Expression**
   - On **Pub/Sub** > **Subscriptions**, click `{{subscription_name}}`.
   - On the **Details** tab, confirm:
     - **Subscription ID** is `{{subscription_name}}`.
     - **Topic name** is `projects/{{project_id}}/topics/{{topic_name}}`.
     - **Delivery type** is **Pull**.
     - **Subscription filter** is `attributes.severity = "CRITICAL"`.
   - Optionally, open topic `{{topic_name}}` > **Messages** > **Publish message**, add attribute `severity` = `CRITICAL`, publish it, and pull from `{{subscription_name}}` on its **Messages** tab to verify delivery (and acknowledge the test message afterward).

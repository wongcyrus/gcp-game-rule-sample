# Pub/Sub Topic and Pull Subscription

## Overview

In this task, you will create a Google Cloud Pub/Sub topic named `{{topic_name}}` and attach a standard **Pull** subscription named `{{subscription_name}}` in project `{{project_id}}` using the Google Cloud Console.

## Step-by-Step Guide (Google Cloud Console)

1. Open the Google Cloud Console (`https://console.cloud.google.com`) and select project `{{project_id}}` from the project selector at the top of the page.
2. Open the left navigation menu and go to **Pub/Sub** > **Topics**.
3. Click **Create topic**.
4. In the **Topic ID** field, enter `{{topic_name}}`.
5. Uncheck **Add a default subscription** (so you create your named subscription explicitly), leave the remaining default options as-is, and click **Create**.
6. In the left navigation menu under **Pub/Sub**, go to **Subscriptions**.
7. Click **Create subscription**.
8. In the **Subscription ID** field, enter `{{subscription_name}}`.
9. In the **Select a Cloud Pub/Sub topic** drop-down list, select `{{topic_name}}`.
10. Under **Delivery type**, select **Pull**.
11. Keep the remaining default settings and click **Create**.

## Verify Before Submitting

1. On the **Pub/Sub** > **Topics** page, confirm that `{{topic_name}}` appears in the list of topics.
2. On the **Pub/Sub** > **Subscriptions** page, click `{{subscription_name}}` and confirm:
   - **Topic**: `{{topic_name}}`
   - **Delivery type**: `Pull`

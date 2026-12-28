# Secret Manager Baseline Secret

## Overview

In this task, you will create a baseline Google Cloud Secret Manager secret named `{{secret_id}}` in project `{{project_id}}` with **Automatic** replication and store an initial enabled secret version with the plaintext value `{{secret_value}}` using the Google Cloud Console.

## Step-by-Step Guide (Google Cloud Console)

1. Open the Google Cloud Console (`https://console.cloud.google.com`) and select project `{{project_id}}` from the project selector at the top of the page.
2. Open the left navigation menu and go to **Security** > **Secret Manager** (or search for **Secret Manager** in the top search bar).
3. On the **Secret Manager** page, click **Create secret**.
4. In the **Name** field, enter `{{secret_id}}`.
5. In the **Secret value** field, enter `{{secret_value}}`.
6. Under **Replication policy**, ensure **Automatic** is selected (leave the remaining optional fields such as rotation, notifications, and labels at their defaults).
7. Click **Create secret**.

## Verify Before Submitting

1. On the **Secret Manager** page, click `{{secret_id}}` to open its details view.
2. In the **Versions** table, confirm that version `1` appears with status **Enabled**.
3. In the **Actions** column (three-dot menu) for version `1`, click **View secret value** and verify it displays `{{secret_value}}`, then click **Done**.
4. Open the **Overview** tab (or **Replication** section) and confirm the replication policy is set to **Automatic**.

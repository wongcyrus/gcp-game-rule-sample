# Artifact Registry Container Catalog

## Overview

In this task, you will create a standalone Google Cloud Artifact Registry repository named `{{repository_id}}` in region `{{gcp_region}}` within project `{{project_id}}`. You will configure it with the **Docker** format and **Standard** mode using the Google Cloud Console.

## Step-by-Step Guide (Google Cloud Console)

1. Open the Google Cloud Console (`https://console.cloud.google.com`) and select project `{{project_id}}` from the project selector at the top of the page.
2. Open the left navigation menu and go to **Artifact Registry** > **Repositories**.
3. Click **Create Repository** at the top of the **Repositories** page.
4. In the **Name** field, enter `{{repository_id}}`.
5. Under **Format**, select **Docker**.
6. Under **Mode**, ensure **Standard** is selected.
7. Under **Location Type**:
   - Select **Region**.
   - In the **Region** drop-down list, choose `{{gcp_region}}`.
8. Keep the default settings for **Encryption** (Google-managed encryption key) and **Cleanup policies**, then click **Create**.

## Verify Before Submitting

1. On the **Artifact Registry** > **Repositories** page, locate `{{repository_id}}` in the repository list.
2. Confirm the row and repository details show:
   - **Repository name**: `{{repository_id}}`
   - **Format**: `Docker`
   - **Mode**: `Standard`
   - **Location**: `{{gcp_region}}`

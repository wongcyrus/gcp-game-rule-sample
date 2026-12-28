# Artifact Registry Remote Repository Proxy

## Overview
In this task, you will create a new Artifact Registry **Remote** Docker repository named `{{repository_id}}` in region `{{gcp_region}}` of project `{{project_id}}` configured with **Docker Hub** as its public upstream source. Once created, the repository acts as a regional pull-through caching proxy for Docker Hub container images.

## Step-by-Step Guide (Google Cloud Console)

1. **Open Artifact Registry in the Google Cloud Console**
   - Sign in to the Google Cloud Console and verify that project `{{project_id}}` is selected in the top project switcher.
   - Open the navigation menu (**☰**) and go to **Artifact Registry** > **Repositories** (or search for **Artifact Registry** in the top search bar).
   - Click **Create Repository** at the top of the **Repositories** page.

2. **Configure Repository Name, Format, and Mode**
   - In the **Name** field, enter `{{repository_id}}`.
   - Under **Format**, select **Docker**.
   - Under **Mode**, select **Remote** (do **not** leave it set to **Standard**).

3. **Configure the Docker Hub Upstream Source**
   - Under **Remote repository upstream**, select **Public repository** as the upstream source type.
   - From the **Repository** dropdown, choose **Docker Hub**.
   - Leave **Upstream credentials** empty for unauthenticated public pulls (or keep the default unauthenticated public setting).

4. **Select the Region and Create the Repository**
   - Under **Location type**, select **Region**.
   - From the **Region** dropdown, choose `{{gcp_region}}`.
   - Review your settings and click **Create** to provision the remote repository proxy.

## Verify Before Submitting

1. **Confirm Remote Proxy Configuration on `{{repository_id}}`**
   - On the **Artifact Registry** > **Repositories** page, verify that `{{repository_id}}` appears in region `{{gcp_region}}` with format **Docker** and mode **Remote**.
   - Click `{{repository_id}}` to open its repository details page (or click **Edit repository**) and confirm that the **Upstream** configuration is set to **Public repository: Docker Hub**.

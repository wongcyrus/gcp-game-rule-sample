# Cloud Storage Bucket Baseline Configuration

## Overview

In this task, you will create a standalone Google Cloud Storage bucket named `{{bucket_name}}` in region `{{gcp_region}}` within project `{{project_id}}`. You will configure it with the **Standard** storage class, **Uniform** bucket-level access, and **Enforced** public access prevention using the Google Cloud Console.

## Step-by-Step Guide (Google Cloud Console)

1. Open the Google Cloud Console (`https://console.cloud.google.com`) and select project `{{project_id}}` from the project selector at the top of the page.
2. Open the left navigation menu and go to **Cloud Storage** > **Buckets**.
3. Click **Create** to open the **Create a bucket** wizard.
4. Under **Name your bucket**, enter `{{bucket_name}}` and click **Continue**.
5. Under **Choose where to store your data**:
   - Select **Region** as the location type.
   - Choose `{{gcp_region}}` from the **Region** drop-down list.
   - Click **Continue**.
6. Under **Choose a storage class for your data**:
   - Select **Set a default class** and ensure **Standard** is selected.
   - Click **Continue**.
7. Under **Choose how to control access to objects**:
   - Ensure **Enforce public access prevention on this bucket** is checked.
   - Under **Access control**, select **Uniform**.
   - Click **Continue**.
8. Under **Choose how to protect object data**, keep the default settings and click **Create**.
9. If a **Public access will be prevented** confirmation dialog appears, click **Confirm**.

## Verify Before Submitting

1. On the **Cloud Storage** > **Buckets** page, click the bucket name `{{bucket_name}}`.
2. Open the **Configuration** tab and confirm the following values:
   - **Location type**: `Region`
   - **Location**: `{{gcp_region}}`
   - **Default storage class**: `Standard`
   - **Public access**: `Prevented` (Enforced)
   - **Access control**: `Uniform`

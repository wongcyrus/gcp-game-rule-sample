# Cloud Scheduler HTTP OIDC Authorization

## Diagnosis
Cloud Scheduler job `{{job_name}}` in region `{{gcp_region}}` of project `{{project_id}}` is already wired to invoke the protected Cloud Run service `{{service_name}}` using an OIDC token for service account `{{service_account_id}}@{{project_id}}.iam.gserviceaccount.com`, but its execution schedule and retry policy are misconfigured for production reliability:
- The cron schedule is set to run hourly (`0 * * * *`) in `Etc/UTC` instead of every 15 minutes (`*/15 * * * *`) in `America/New_York`.
- Its retry settings allow only `1` retry attempt with a short `30s` max backoff and `0s` max retry duration, leaving transient failures under-protected.

## Step-by-Step Guide (Google Cloud Console)

1. **Open the Cloud Scheduler Job**
   - Sign in to the Google Cloud Console and confirm that project `{{project_id}}` is selected in the top project switcher.
   - Open the navigation menu (**☰**) and go to **Cloud Scheduler** (or search for **Cloud Scheduler** in the top search bar).
   - Locate job `{{job_name}}` in region `{{gcp_region}}`.
   - Click the **⋮** (More actions) menu on the row for `{{job_name}}` and select **Edit** (or click `{{job_name}}` and click **Edit** at the top of the job details page).

2. **Update the Schedule and Timezone**
   - In the **Define the schedule** section:
     - Set **Frequency** to `*/15 * * * *`.
     - Set **Timezone** to `America/New_York` (Eastern Time).
   - Click **Continue**.

3. **Verify the HTTP Target and OIDC Authentication**
   - In the **Configure the execution** section, verify (do not remove) the existing target and authentication settings:
     - **Target type**: `HTTP`
     - **URL**: the HTTPS URL of Cloud Run service `{{service_name}}`
     - **HTTP method**: `POST`
     - **Auth header**: `Add OIDC token`
     - **Service account**: `{{service_account_id}}@{{project_id}}.iam.gserviceaccount.com`
     - **Audience**: matches the Cloud Run service `{{service_name}}` URL
   - Click **Continue**.

4. **Configure Production Retry Parameters**
   - In the **Configure optional settings** section, expand or fill in the retry fields:
     - **Attempt deadline**: keep `180s`
     - **Max retry attempts**: `3`
     - **Max retry duration**: `600s`
     - **Min backoff duration**: `10s`
     - **Max backoff duration**: `300s`
     - **Max doublings**: `3`
   - Click **Update** to save the changes to `{{job_name}}`.

## Verify Before Submitting

1. **Confirm Job State, Schedule, and Timezone**
   - On the **Cloud Scheduler** page in `{{project_id}}`, click `{{job_name}}` (`{{gcp_region}}`) and confirm **State** is **Enabled**, **Frequency** shows `*/15 * * * *`, and **Timezone** shows `America/New_York`.

2. **Confirm OIDC Target and Retry Policy**
   - On the job details view, verify **Auth header** uses **OIDC token** with service account `{{service_account_id}}@{{project_id}}.iam.gserviceaccount.com` targeting `{{service_name}}`.
   - Verify the retry configuration displays **Max retry attempts** `3`, **Max retry duration** `600s`, **Min backoff duration** `10s`, **Max backoff duration** `300s`, and **Max doublings** `3`.

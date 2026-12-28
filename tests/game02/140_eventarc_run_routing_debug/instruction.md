# Eventarc Cloud Run Event Routing Debug

## Diagnosis
Eventarc trigger `{{trigger_name}}` in region `{{gcp_region}}` of project `{{project_id}}` has two routing misconfigurations:
1. **Wrong Event Type Filter**: Its `type` matching criterion is currently set to `google.cloud.storage.object.v1.deleted` instead of `google.cloud.storage.object.v1.finalized`, so object upload/creation events in bucket `{{bucket_name}}` are ignored and never routed.
2. **Default Destination Path**: Its Cloud Run destination points to the root path `/` on service `{{service_name}}` instead of the expected custom HTTP destination path `/events`.

Because of these mismatches, uploading objects to `{{bucket_name}}` never triggers a `POST /events` delivery to `{{service_name}}`.

## Step-by-Step Guide (Google Cloud Console)

1. **Inspect the Misconfigured Eventarc Trigger**
   - Sign in to the Google Cloud Console and confirm that project `{{project_id}}` is selected in the top project switcher.
   - Open the navigation menu (**☰**) and go to **Eventarc** > **Triggers** (or search for **Eventarc** in the top search bar).
   - Click on trigger `{{trigger_name}}` in region `{{gcp_region}}` to open its details page.
   - Under **Trigger filters** (or **Event filters**), note that `type` is currently `google.cloud.storage.object.v1.deleted` and the Cloud Run **URL path** is `/`.

2. **Fix the Event Type Filter and Destination Path**
   - On the trigger details page for `{{trigger_name}}`, click **Edit** at the top of the page.
   - Under **Event type**, change the value from `google.cloud.storage.object.v1.deleted` to `google.cloud.storage.object.v1.finalized` (**Cloud Storage** > **google.cloud.storage.object.v1.finalized**).
     - *Note*: If the Console locks the **Event type** field in edit mode, return to **Eventarc** > **Triggers**, delete `{{trigger_name}}`, and click **Create trigger** using the exact same trigger name `{{trigger_name}}`, region `{{gcp_region}}`, **Event provider** = `Cloud Storage`, **Event type** = `google.cloud.storage.object.v1.finalized`, and **Bucket** = `{{bucket_name}}`.
   - Verify the **Bucket** filter is set to `{{bucket_name}}`.
   - Under **Service account**, verify `{{service_account_id}}@{{project_id}}.iam.gserviceaccount.com` is selected.
   - Under **Event destination**:
     - Keep **Destination type** set to **Cloud Run**.
     - Select Cloud Run service `{{service_name}}` in region `{{gcp_region}}`.
     - Set **URL path** (HTTP destination path) to `/events`.
   - Click **Save** (or **Create** if recreating) and wait for the trigger status to finish updating.

3. **Confirm Cloud Run Invoker IAM Permission**
   - Open the navigation menu (**☰**) and go to **Cloud Run** (or search for **Cloud Run**).
   - Select service `{{service_name}}` in region `{{gcp_region}}` and open the **Security** (or **Permissions**) tab.
   - Confirm that `{{service_account_id}}@{{project_id}}.iam.gserviceaccount.com` is listed with the **Cloud Run Invoker** (`roles/run.invoker`) role. If missing, click **Add Principal**, enter `{{service_account_id}}@{{project_id}}.iam.gserviceaccount.com`, assign **Cloud Run Invoker**, and click **Save**.

## Verify Before Submitting

1. **Check Trigger Configuration in Eventarc**
   - On **Eventarc** > **Triggers** > `{{trigger_name}}`, verify:
     - **Location**: `{{gcp_region}}`
     - **Event filters**: `type = google.cloud.storage.object.v1.finalized` and `bucket = {{bucket_name}}`
     - **Destination**: Cloud Run service `{{service_name}}` with URL path `/events`
     - **Service account**: `{{service_account_id}}@{{project_id}}.iam.gserviceaccount.com`
     - No error banners or warning conditions appear on the trigger.

2. **Test Live Event Delivery**
   - Open **Cloud Storage** > **Buckets** > `{{bucket_name}}`, upload a small test text file, and wait 15–30 seconds.
   - Open **Cloud Run** > `{{service_name}}` > **Logs** and confirm an incoming `POST` request to `/events` with HTTP status `200` appears.

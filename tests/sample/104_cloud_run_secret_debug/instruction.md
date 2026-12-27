# Cloud Run Secret Manager Integration Debug

## Diagnosis
Cloud Run service `{{service_name}}` in region `{{gcp_region}}` runs under runtime service account `{{service_account_id}}@{{project_id}}.iam.gserviceaccount.com`. Right now, that service account only has **Secret Manager Viewer** (`roles/secretmanager.viewer`) on secret `{{secret_id}}`, which allows viewing metadata but does **not** grant `secretmanager.versions.access` to read secret payloads. When Cloud Run attempts to start a revision referencing `{{secret_id}}` as an environment variable without `roles/secretmanager.secretAccessor`, revision deployment fails during secret resolution. As a temporary workaround, `APP_API_KEY` on `{{service_name}}` currently holds a placeholder string instead of a Secret Manager reference.

## Step-by-Step Guide (Google Cloud Console)

1. **Grant Least-Privilege Secret Access in Secret Manager**
   - Sign in to the Google Cloud Console and verify that project `{{project_id}}` is selected in the top project switcher.
   - Open the navigation menu (**☰**) and go to **Security** > **Secret Manager** (or search for **Secret Manager** in the top search bar).
   - Click on secret `{{secret_id}}` to open its details page, then select the **Permissions** tab.
   - Click **Grant access**.
   - In **New principals**, enter `{{service_account_id}}@{{project_id}}.iam.gserviceaccount.com`.
   - Under **Select a role**, choose **Secret Manager** > **Secret Manager Secret Accessor** (`roles/secretmanager.secretAccessor`). Do **not** select `Secret Manager Admin`.
   - Click **Save**.
   - Optionally, locate the existing `Secret Manager Viewer` binding for `{{service_account_id}}@{{project_id}}.iam.gserviceaccount.com` on this tab and remove it to keep permissions minimal.

2. **Configure the Secret Environment Variable on Cloud Run**
   - Open the navigation menu (**☰**) and go to **Cloud Run** (or search for **Cloud Run**).
   - Click on service `{{service_name}}` in region `{{gcp_region}}`.
   - Click **Edit & deploy new revision** at the top of the page.
   - Open the **Container(s)** configuration section and verify under **Security** that **Service account** is set to `{{service_account_id}}@{{project_id}}.iam.gserviceaccount.com`.
   - Select the **Variables & Secrets** tab inside the container editor.
   - Under **Environment variables**, delete the placeholder `APP_API_KEY` plaintext entry if present.
   - Under **Secrets**, click **Reference a secret**:
     - For **Secret**, select `{{secret_id}}`.
     - For **Reference method**, select **Exposed as environment variable**.
     - For **Name**, enter `APP_API_KEY`.
     - For **Version**, select `latest`.
     - Click **Done**.

3. **Deploy the Updated Cloud Run Revision**
   - Review the **Variables & Secrets** summary to verify `APP_API_KEY` references `{{secret_id}}` (`latest`) and no plaintext `APP_API_KEY` remains.
   - Click **Deploy** at the bottom of the page and wait for the new revision to finish rolling out.

## Verify Before Submitting

1. **Confirm Secret Manager IAM Permissions**
   - On **Secret Manager** > `{{secret_id}}` > **Permissions**, confirm `{{service_account_id}}@{{project_id}}.iam.gserviceaccount.com` is listed with **Secret Manager Secret Accessor** (`roles/secretmanager.secretAccessor`) and does not have `Secret Manager Admin`.

2. **Confirm Cloud Run Revision Health and Secret Binding**
   - On **Cloud Run** > `{{service_name}}` > **Revisions**, confirm the latest revision displays a green checkmark (**Ready**) and serves 100% of traffic.
   - Open the **Variables & Secrets** (or **YAML**) view for the active revision and confirm `APP_API_KEY` points to secret `{{secret_id}}` at version `latest` and that the **Service account** is `{{service_account_id}}@{{project_id}}.iam.gserviceaccount.com`.

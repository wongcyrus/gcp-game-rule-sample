# Secret Manager Automatic Rotation Configuration

## Diagnosis
Secret `{{secret_id}}` in project `{{project_id}}` has an enabled initial secret version, but its automated rotation configuration is incomplete:
- No **Pub/Sub notification topic** is attached to `{{secret_id}}`, so Secret Manager cannot emit rotation event notifications.
- No **rotation schedule** (rotation period or next rotation time) is configured on `{{secret_id}}`.

Note: Secret Manager requires at least one Pub/Sub notification topic to be configured on a secret before a rotation schedule can be enabled.

## Step-by-Step Guide (Google Cloud Console)

1. **Open Secret Manager and Inspect the Secret**
   - Sign in to the Google Cloud Console and confirm that project `{{project_id}}` is selected in the top project switcher.
   - Open the navigation menu (**☰**) and go to **Security** > **Secret Manager** (or search for **Secret Manager** in the top search bar).
   - Click on secret `{{secret_id}}` in the secrets list to open its **Secret details** page.
   - Inspect the **Overview** / **Details** tab and confirm that **Rotation** is currently not configured and no **Notifications** topic is attached.

2. **Edit the Secret to Link the Pub/Sub Notification Topic**
   - On the **Secret details** page for `{{secret_id}}`, click **Edit secret** at the top of the page.
   - Scroll to the **Notifications** section and click **Add topic** (or select a topic from the **Select a Pub/Sub topic** dropdown).
   - Select the topic `{{topic_name}}` (`projects/{{project_id}}/topics/{{topic_name}}`).
   - If the Console displays a prompt asking to grant the **Secret Manager Service Agent** the **Pub/Sub Publisher** (`roles/pubsub.publisher`) role on `{{topic_name}}`, click **Grant** so Secret Manager is authorized to publish rotation notifications.

3. **Configure the 30-Day Automatic Rotation Schedule**
   - Still on the **Edit secret** page for `{{secret_id}}`, locate and expand the **Rotation** section.
   - Check or enable **Rotation** (set a rotation schedule).
   - For **Rotation period**, enter `30` and choose **days** (equivalent to `2592000` seconds).
   - For **Next rotation** (starting date and time), set a future UTC/local date and time (at least 5 minutes in the future, such as 30 days from today).
   - Click **Update secret** to save your changes.

## Verify Before Submitting

1. **Confirm Secret Rotation and Notification Settings**
   - Return to **Security** > **Secret Manager** > `{{secret_id}}` > **Overview** (or **Details**).
   - Under **Notifications**, confirm `projects/{{project_id}}/topics/{{topic_name}}` is listed.
   - Under **Rotation**, confirm the **Rotation period** shows **30 days** (`2592000s`) and a future **Next rotation** timestamp is displayed.

2. **Confirm Existing Secret Version Remains Enabled**
   - Under the **Versions** table on `{{secret_id}}`, confirm version `1` remains in the **Enabled** state.

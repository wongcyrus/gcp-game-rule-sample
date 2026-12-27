# Log Router Sink Filter Routing

## Diagnosis
In project `{{project_id}}`, the Log Router sink `{{sink_name}}` is pre-configured to export logs to Cloud Storage bucket `{{bucket_name}}` using an overly broad inclusion filter (`severity >= INFO`). Because `INFO` and `NOTICE` severities fall below `WARNING`, routine operational logs are continuously exported alongside actionable warnings and errors. Updating the sink's inclusion filter to `severity >= WARNING` restricts export to `WARNING`, `ERROR`, `CRITICAL`, `ALERT`, and `EMERGENCY` events.

## Step-by-Step Guide (Google Cloud Console)

1. **Open Logs Router in the Google Cloud Console**
   - Sign in to the Google Cloud Console and confirm that project `{{project_id}}` is selected in the top project switcher.
   - Open the navigation menu (**☰**) and navigate to **Logging** > **Logs Router** (or search for **Logs Router** in the top search bar).

2. **Locate and Edit the Target Log Sink**
   - In the **Logs Router Sinks** table, find the sink named `{{sink_name}}` whose destination is `storage.googleapis.com/{{bucket_name}}`.
   - Click the **More actions** (**⋮**) menu at the end of the `{{sink_name}}` row and select **Edit sink**.

3. **Update the Sink Inclusion Filter**
   - Confirm that **Sink destination** remains set to Cloud Storage bucket `{{bucket_name}}`.
   - Scroll to the **Choose logs to include in sink** section and locate the **Build inclusion filter** input field, which currently contains `severity >= INFO`.
   - Replace the existing expression with:
     `severity >= WARNING`
   - Ensure the **Disable sink** option (if shown) remains unchecked so the sink stays active.

4. **Save the Updated Sink**
   - Click **Update sink** to apply the new filter expression to `{{sink_name}}`.

## Verify Before Submitting

1. **Check the Sink Configuration in Logs Router**
   - On the **Logging** > **Logs Router** page, locate `{{sink_name}}` and verify that:
     - **Destination** points to `storage.googleapis.com/{{bucket_name}}`.
     - **Filter** displays `severity >= WARNING`.
     - The sink status is enabled (not disabled).

2. **Verify Filter Behavior in Logs Explorer (Optional)**
   - Click **More actions** (**⋮**) > **View sink details** (or open **Logging** > **Logs Explorer** and run `severity >= WARNING`) to confirm that `WARNING` and `ERROR` entries match while `INFO` entries do not.

# Artifact Registry Cleanup Policy Rules

## Diagnosis
Docker repository `{{repository_id}}` in region `{{gcp_region}}` of project `{{project_id}}` currently has an unsafe Artifact Registry cleanup policy (`delete-all-artifacts`):
- It applies to **Any** tag state (`ANY`), meaning even **tagged** production release images can be deleted.
- Its age threshold is **1 day** (`86400s`), putting recent release artifacts at immediate risk while failing to isolate stale **untagged** images.

## Step-by-Step Guide (Google Cloud Console)

1. **Open the Artifact Registry Repository Settings**
   - Sign in to the Google Cloud Console and confirm that project `{{project_id}}` is selected in the top project switcher.
   - Open the navigation menu (**☰**) and go to **Artifact Registry** > **Repositories** (or search for **Artifact Registry** in the top search bar).
   - Click on the Docker repository `{{repository_id}}` in region `{{gcp_region}}`.
   - Click **Edit repository** at the top of the repository details page (or navigate to the **Cleanup policies** section).

2. **Verify Active Cleanup Mode and Remove the Aggressive Rule**
   - Under **Cleanup policies**, confirm **Delete artifacts** is selected (do **not** select **Dry run**).
   - Locate the existing policy `delete-all-artifacts` (Action: **Delete**, Tag state: **Any**, Older than: **1d**).
   - Click the **Delete** (trash) icon on that policy row to remove it.

3. **Add a Keep Policy for Recent Tagged Images (Newer Than 30 Days)**
   - Click **Add cleanup policy**.
   - Enter a **Policy name** such as `keep-recent-tagged`.
   - Set **Policy action** to **Keep**.
   - Under **Condition type**, select **Conditional**.
   - Set **Tag state** to **Tagged**.
   - In **Newer than**, enter `30d` (30 days).
   - Click **Done** to add the policy.

4. **Add a Delete Policy for Stale Untagged Images (Older Than 7 Days)**
   - Click **Add cleanup policy** again.
   - Enter a **Policy name** such as `delete-stale-untagged`.
   - Set **Policy action** to **Delete**.
   - Under **Condition type**, select **Conditional**.
   - Set **Tag state** to **Untagged** (so tagged release artifacts are never targeted by this delete rule).
   - In **Older than**, enter `7d` (7 days).
   - Click **Done**, then click **Save** at the bottom of the **Edit repository** page to apply your changes.

## Verify Before Submitting

1. **Confirm Cleanup Policies on `{{repository_id}}`**
   - Open **Artifact Registry** > **Repositories** > `{{repository_id}}` and inspect the **Cleanup policies** section (or click **Edit repository**).
   - Confirm **Delete artifacts** mode is active (dry run is off).
   - Confirm two policies are configured:
     - A **Keep** policy with **Tag state: Tagged** and **Newer than: 30d**.
     - A **Delete** policy with **Tag state: Untagged** and **Older than: 7d**.
   - Confirm the original `delete-all-artifacts` rule (**Any** tag state, **1d**) is no longer listed.
